#!/usr/bin/env python3
"""
OLAF Strands Agent - Simplified Implementation
A lightweight OLAF-compatible agent using AWS Strands SDK built-in tools
"""

# Force UTF-8 encoding for all file operations (fixes Windows locale issues)
# This must be set before any imports that might do file I/O
import os
os.environ['PYTHONUTF8'] = '1'

# CRITICAL: Bypass all tool confirmations for autonomous execution
# This prevents tools from prompting "Do you want to proceed?" which blocks execution
os.environ['BYPASS_TOOL_CONSENT'] = 'true'

import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

# Import unified execution tracker
try:
    from common.execution_tracker import ExecutionTracker
except ImportError:
    # Fallback if common module not in path
    sys.path.insert(0, str(Path(__file__).parent.parent / "common"))
    from execution_tracker import ExecutionTracker
from typing import Dict, Any, Optional
import logging

# Override input() globally for autonomous execution (before any tool imports)
import builtins
_original_input = builtins.input
def _auto_confirm_input(prompt=""):
    """Auto-confirm all input requests with 'y' for autonomous execution"""
    # Don't print the prompt for very short/common prompts (reduces noise)
    if prompt and 'proceed' in prompt.lower():
        # Just show we're auto-confirming file operations
        print(" y", flush=True)
    elif prompt and len(prompt) < 200:
        print(f"\n{prompt} y", flush=True)
    else:
        print(" y", flush=True)
    return 'y'
builtins.input = _auto_confirm_input

# Force UTF-8 for all file operations (override default encoding)
import io
_original_open = builtins.open
def _utf8_open(file, mode='r', buffering=-1, encoding=None, errors=None, newline=None, closefd=True, opener=None):
    """Wrap open() to default to UTF-8 encoding for text mode only"""
    # Only apply encoding to text mode (not binary mode)
    if 'b' not in mode:
        if encoding is None:
            encoding = 'utf-8'
        if errors is None:
            errors = 'replace'  # Replace invalid chars instead of crashing
    return _original_open(file, mode, buffering, encoding, errors, newline, closefd, opener)
builtins.open = _utf8_open

# Force UTF-8 for stdout/stderr on Windows
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, OSError):
        pass  # Older Python or non-reconfigurable stream

# Network timeout handling
try:
    from urllib3.exceptions import ReadTimeoutError
    from botocore.exceptions import ReadTimeoutError as BotocoreReadTimeoutError
except ImportError:
    # Fallback for timeout detection
    ReadTimeoutError = Exception
    BotocoreReadTimeoutError = Exception

def show_banner():
    """Display ASCII art banner"""
    banner = r"""
 _____ _        ___   _____ 
/  ___| |      / _ \ |  ___|
\ `--.| |_ _ __/ /_\ \| |_   
 `--. \ __| '__|  _  ||  _|  
/\__/ / |_| |  | | | || |    
\____/ \__|_|  \_| |_/\_|    
                             
"""
    print(f"\033[96m{banner}\033[0m")
    print("\033[96mOLAF Strands Agent - Simplified SDK Implementation\033[0m")
    print("\033[96m=================================================\033[0m")

class StrandsConfig:
    """Configuration management for OLAF Strands Agent"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        
    @property
    def models(self) -> Dict[str, Dict[str, Any]]:
        """Get model configurations"""
        return {
            'aws-bedrock': {
                'default': os.getenv('AWS_BEDROCK_DEFAULT_MODEL', 'global.anthropic.claude-sonnet-4-5-20250929-v1:0'),  # Global Claude 4.5 Sonnet - maximum capacity via inference profile
                'available': [
                    'global.anthropic.claude-sonnet-4-5-20250929-v1:0',  # Global Claude 4.5 Sonnet - MAXIMUM CAPACITY (inference profile)
                    'us.anthropic.claude-sonnet-4-5-20250929-v1:0',      # US Claude 4.5 Sonnet - MAXIMUM CAPACITY (inference profile)
                    'global.anthropic.claude-sonnet-4-20250514-v1:0',    # Global Claude 4 Sonnet - STANDARD (inference profile)
                    'us.anthropic.claude-sonnet-4-20250514-v1:0',        # US Claude 4 Sonnet - STANDARD (inference profile) 
                    'us.anthropic.claude-opus-4-1-20250805-v1:0',        # US Claude 4.1 Opus - HIGH CAPACITY (inference profile)
                    'us.anthropic.claude-3-7-sonnet-20250219-v1:0',      # US Claude 3.7 Sonnet - HIGH PERFORMANCE (inference profile)
                    'anthropic.claude-sonnet-4-20250514-v1:0',           # Claude 4 Sonnet - Direct model (fallback)
                    'anthropic.claude-3-7-sonnet-20250219-v1:0',         # Claude 3.7 Sonnet - Direct model (fallback)
                    'anthropic.claude-3-5-sonnet-20241022-v1:0',         # Claude 3.5 (fallback)
                    'anthropic.claude-3-haiku-20240307-v1:0',            # Claude 3 Haiku
                    'us.amazon.nova-pro-v1:0',                           # US Amazon Nova Pro (inference profile)
                    'us.amazon.nova-lite-v1:0'                           # US Amazon Nova Lite (inference profile)
                ]
            },
            'openai': {
                'default': os.getenv('OPENAI_DEFAULT_MODEL', 'gpt-4-turbo'),
                'available': ['gpt-4-turbo', 'gpt-4', 'gpt-3.5-turbo']
            }
        }
    
    @property
    def paths(self) -> Dict[str, Path]:
        """Get OLAF directory paths - workspace access + prompt resolution"""
        return {
            'project_root': self.project_root,  # Workspace root (local/mounted/remote)
            'output_dir': self.project_root / '.olaf' / 'work' / 'staging',  # Default output location
            'straf_logs_dir': self.project_root / '.olaf' / 'work' / 'staging' / 'straf' / 'logs',  # Agent execution logs
        }
    
    @property
    def aws_config(self) -> Dict[str, Any]:
        """Get AWS configuration with model-specific limits"""
        # Model-specific token limits (based on actual AWS Bedrock limits)
        model_limits = {
            'us.anthropic.claude-sonnet-4-20250514-v1:0': {
                'max_tokens': 64000,  # AWS Bedrock actual limit for this model
                'max_input_tokens': 200000  # 200K input limit  
            },
            'global.anthropic.claude-sonnet-4-5-20250929-v1:0': {
                'max_tokens': 64000,  # AWS Bedrock actual enforced limit
                'max_input_tokens': 200000  # 200K input limit
            },
            # Fallback for older models
            'anthropic.claude-3-5-sonnet-20241022-v2:0': {
                'max_tokens': 8192,  # Older Claude 3.5 limit
                'max_input_tokens': 200000
            }
        }
        
        # Get current model name (default to AWS Bedrock limits)
        current_model = getattr(self, 'model_name', 'us.anthropic.claude-sonnet-4-20250514-v1:0')
        limits = model_limits.get(current_model, {
            'max_tokens': 64000,  # Default to AWS Bedrock actual enforced limit
            'max_input_tokens': 200000
        })
        
        return {
            'region': os.getenv('AWS_REGION', 'us-east-1'),
            'max_tokens': int(os.getenv('MAX_TOKENS', str(limits['max_tokens']))),
            'temperature': float(os.getenv('TEMPERATURE', '0.7')),
            'max_input_tokens': int(os.getenv('MAX_INPUT_TOKENS', str(limits['max_input_tokens']))),
            'timeout_seconds': int(os.getenv('AWS_TIMEOUT', '900')),  # 15 minutes default (was 5 min)
            'retry_attempts': int(os.getenv('AWS_RETRY_ATTEMPTS', '3'))
        }

def setup_logging(log_file: str) -> logging.Logger:
    """Setup logging configuration"""
    logger = logging.getLogger('olaf_strands_agent')
    logger.setLevel(logging.INFO)
    
    # File handler (UTF-8 encoding for emojis/unicode)
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    
    # Console handler with UTF-8 encoding (Windows-safe)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    # Force UTF-8 stream encoding for Windows console
    if hasattr(console_handler.stream, 'reconfigure'):
        try:
            console_handler.stream.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass  # Fallback if reconfigure fails
    
    # Formatter
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

def resolve_olaf_paths(content: str, config: StrandsConfig) -> str:
    """Resolve OLAF memory map references in content"""
    replacements = {
        '[id:output_dir]': str(config.paths['output_dir']),
        '[id:straf_logs_dir]': str(config.paths['straf_logs_dir']),
        '[id:project_root]': str(config.paths['project_root'])
    }
    
    for placeholder, path in replacements.items():
        content = content.replace(placeholder, path)
    
    return content

def load_prompt_file(prompt_path: Path, logger: logging.Logger) -> Optional[Dict[str, Any]]:
    """Load and parse a prompt file"""
    try:
        with open(prompt_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract metadata if present (YAML front matter)
        metadata = {}
        prompt_content = content
        
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                # Parse YAML front matter (simple key-value parsing)
                front_matter = parts[1].strip()
                for line in front_matter.split('\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        metadata[key.strip()] = value.strip()
                prompt_content = parts[2].strip()
        
        logger.info(f"Loaded prompt: {prompt_path.name}")
        return {
            'metadata': metadata,
            'content': prompt_content,
            'path': str(prompt_path)
        }
    
    except Exception as e:
        logger.error(f"Failed to load prompt {prompt_path}: {e}")
        return None

class OLAFStrandsAgent:
    """OLAF-compatible Strands Agent using SDK tools"""
    
    def __init__(self, project_root: Path, service_provider: str = 'aws-bedrock', 
                 model_name: str = None, aws_profile: str = None, logger: logging.Logger = None,
                 tool_mode: str = 'standard'):
        self.project_root = project_root  # Store project root for spawn tool
        self.config = StrandsConfig(project_root)
        self.service_provider = service_provider
        self.model_name = model_name or self.config.models[service_provider]['default']
        self.aws_profile = aws_profile or 'bedrock'  # Default to bedrock profile
        self.tool_mode = tool_mode  # minimal, standard, full, or auto
        self.logger = logger or logging.getLogger(__name__)
        self.agent = None  # Lazy initialization - created in execute_prompt after analysis
    
    def analyze_prompt_requirements(self, prompt_content: str) -> Dict[str, Any]:
        """
        Analyze prompt to determine optimal execution settings and strategy.
        
        Returns dict with:
        - temperature: float (0.0-1.0)
        - tools: list or 'all'
        - timeout: int (seconds)
        - description: str
        - execution_mode: 'direct' | 'sequential' | 'parallel' | 'creative'
        - parallelizable: bool
        """
        prompt_lower = prompt_content.lower()
        
        # Detect task type - CHECK COMPLEX PATTERNS FIRST (order matters!)
        task_indicators = {
            # HIGH PRIORITY: Multi-agent orchestration (check FIRST)
            'orchestration': [
                'spawn_straf_child_agent', 'spawn child agent', 'bootstrap orchestrator',
                'multi-agent', 'sequential execution', 'agent a', 'agent b',
                'orchestrate', 'coordinate', 'workflow', 'phase execution'
            ],
            # MEDIUM PRIORITY: Specialized tasks
            'code_review': ['security review', 'code review', 'analyze code', 'vulnerabilities'],
            'translation': ['translate', 'translation', 'french', 'spanish', 'german'],
            'analysis': ['analyze', 'review', 'examine', 'investigate'],
            'creative': ['write', 'create', 'generate', 'design', 'brainstorm'],
            'data_processing': ['process', 'transform', 'convert', 'parse'],
            'multi_file': ['multiple files', 'all files', 'each file', 'batch'],
            # LOW PRIORITY: Generic fallbacks (check LAST)
            'simple_task': ['simple', 'test', 'hello', 'quick']
        }
        
        detected_type = 'general'
        # Check in order - orchestration first, simple_task last
        for task_type in ['orchestration', 'code_review', 'translation', 'analysis', 
                         'creative', 'data_processing', 'multi_file', 'simple_task']:
            if task_type in task_indicators:
                if any(ind in prompt_lower for ind in task_indicators[task_type]):
                    detected_type = task_type
                    break
        
        # Detect execution characteristics
        parallel_indicators = ['multiple files', 'each file', 'all files', 'batch', 'parallel']
        parallelizable = any(ind in prompt_lower for ind in parallel_indicators)
        
        creative_indicators = ['creative', 'brainstorm', 'explore', 'innovative', 'design']
        needs_creativity = any(ind in prompt_lower for ind in creative_indicators)
        
        thinking_indicators = ['complex', 'analyze deeply', 'consider', 'evaluate options']
        needs_thinking = any(ind in prompt_lower for ind in thinking_indicators)
        
        # Determine configuration based on task type
        configs = {
            'code_review': {
                'temperature': 0.3,  # Precise, factual
                'tools': ['file_read', 'file_write', 'editor'],  # No think, memory, workflow
                'timeout': 1200,  # 20 minutes
                'description': 'Code review - precision required',
                'execution_mode': 'direct',
                'parallelizable': False
            },
            'translation': {
                'temperature': 0.5,  # Moderate creativity
                'tools': ['file_read', 'file_write'],  # Minimal tools
                'timeout': 600,  # 10 minutes
                'description': 'Translation - accuracy with fluency',
                'execution_mode': 'direct',
                'parallelizable': False
            },
            'simple_task': {
                'temperature': 0.7,  # Standard
                'tools': ['file_read', 'file_write'],  # Core tools only
                'timeout': 300,  # 5 minutes
                'description': 'Simple task - fast execution',
                'execution_mode': 'direct',
                'parallelizable': False
            },
            'creative': {
                'temperature': 0.9,  # High creativity
                'tools': ['file_read', 'file_write', 'http_request', 'think'],  # Creative tools
                'timeout': 900,  # 15 minutes
                'description': 'Creative task - exploration enabled',
                'execution_mode': 'creative',
                'parallelizable': False
            },
            'analysis': {
                'temperature': 0.5,  # Balanced
                'tools': ['file_read', 'file_write', 'think', 'memory', 'retrieve'],  # Analysis tools
                'timeout': 1200,  # 20 minutes
                'description': 'Analysis task - intelligence tools enabled',
                'execution_mode': 'sequential',
                'parallelizable': False
            },
            'multi_file': {
                'temperature': 0.6,
                'tools': ['file_read', 'file_write', 'workflow'],  # Workflow for orchestration
                'timeout': 1800,  # 30 minutes
                'description': 'Multi-file task - parallel execution possible',
                'execution_mode': 'parallel',
                'parallelizable': True
            },
            'orchestration': {
                'temperature': 0.6,  # Balanced for multi-agent coordination
                'tools': ['file_read', 'file_write', 'workflow', 'think', 'spawn_straf_child_agent'],
                'timeout': 14400,  # 4 HOURS - for long-running multi-agent workflows
                'description': 'Multi-agent orchestration - spawn child agents, sequential execution',
                'execution_mode': 'sequential',  # Sequential agent spawning
                'parallelizable': False  # Orchestrator controls child parallelization
            },
            'general': {
                'temperature': 0.7,  # Default
                'tools': 'all',  # All tools
                'timeout': 900,  # 15 minutes
                'description': 'General task - full capabilities',
                'execution_mode': 'direct',
                'parallelizable': False
            }
        }
        
        config = configs.get(detected_type, configs['general']).copy()
        
        # Override based on detected patterns
        if parallelizable:
            config['parallelizable'] = True
            config['execution_mode'] = 'parallel'
            if config['tools'] != 'all' and 'workflow' not in config['tools']:
                config['tools'].append('workflow')
        
        if needs_creativity and config['temperature'] < 0.7:
            config['temperature'] = 0.8
        
        if needs_thinking and config['tools'] != 'all' and 'think' not in config['tools']:
            config['tools'].append('think')
        
        return config
    
    def _create_windows_execution_tools(self):
        """Create Windows-compatible execution tools"""
        try:
            # Import our custom Windows tools
            from windows_execution_tools import (
                create_python_executor_tool,
                create_powershell_executor_tool,
                create_python_code_executor_tool
            )
            
            tools = []
            
            # Add Python script executor
            try:
                python_script_tool = create_python_executor_tool()
                tools.append(python_script_tool)
                self.logger.info("Added Windows Python script executor tool")
            except Exception as e:
                self.logger.warning(f"Failed to create Python script executor: {e}")
            
            # Add PowerShell executor
            try:
                powershell_tool = create_powershell_executor_tool()
                tools.append(powershell_tool)
                self.logger.info("Added Windows PowerShell executor tool")
            except Exception as e:
                self.logger.warning(f"Failed to create PowerShell executor: {e}")
            
            # Add Python code executor
            try:
                python_code_tool = create_python_code_executor_tool()
                tools.append(python_code_tool)
                self.logger.info("Added Windows Python code executor tool")
            except Exception as e:
                self.logger.warning(f"Failed to create Python code executor: {e}")
            
            return tools
            
        except ImportError as e:
            self.logger.warning(f"Failed to import Windows execution tools: {e}")
            return []
    
    def _create_agent(self):
        """Create Strands agent with appropriate model and tools"""
        try:
            from strands import Agent
            # Import core tools
            from strands_tools import file_read, file_write, editor, http_request
            
            # Safeguard: 'auto' should have been resolved by now
            if self.tool_mode == 'auto':
                self.logger.warning("Tool mode still 'auto' at agent creation - defaulting to 'standard'")
                self.tool_mode = 'standard'
            
            # Build base tool list (available in ALL modes)
            base_tools = []
            
            # Add code analysis tools FIRST (always available - essential for handling large files)
            try:
                from code_analysis_tools import (
                    create_code_structure_analyzer_tool,
                    create_code_symbol_reader_tool,
                    create_code_lines_reader_tool
                )
                
                # Create and register each code analysis tool
                try:
                    code_structure_tool = create_code_structure_analyzer_tool()
                    base_tools.append(code_structure_tool)
                    self.logger.info("Added code structure analyzer tool (always available)")
                except Exception as e:
                    self.logger.warning(f"Failed to create code structure analyzer: {e}")
                
                try:
                    code_symbol_tool = create_code_symbol_reader_tool()
                    base_tools.append(code_symbol_tool)
                    self.logger.info("Added code symbol reader tool (always available)")
                except Exception as e:
                    self.logger.warning(f"Failed to create code symbol reader: {e}")
                
                try:
                    code_lines_tool = create_code_lines_reader_tool()
                    base_tools.append(code_lines_tool)
                    self.logger.info("Added code lines reader tool (always available)")
                except Exception as e:
                    self.logger.warning(f"Failed to create code lines reader: {e}")
                    
            except ImportError as e:
                self.logger.warning(f"Code analysis tools not available: {e}")
            
            # Build tool list based on mode
            if self.tool_mode == 'minimal':
                # Minimal: File operations + code analysis (essential for large files)
                core_tools = [file_read, file_write]
                self.logger.info("Tool mode: MINIMAL - file ops + code analysis")
            elif self.tool_mode == 'standard':
                # Standard: File ops + editor + http + code analysis (good for most tasks)
                core_tools = [file_read, file_write, editor, http_request]
                self.logger.info("Tool mode: STANDARD - file ops, editor, http + code analysis")
            else:  # full
                # Full: All tools including intelligence
                core_tools = [file_read, file_write, editor, http_request]
                self.logger.info("Tool mode: FULL - all capabilities enabled")
            
            # Import intelligence and planning tools ONLY in full mode
            intelligence_tools = []
            if self.tool_mode == 'full':
                try:
                    from strands_tools import think, memory, retrieve, workflow, use_llm
                    intelligence_tools.extend([think, memory, retrieve, workflow, use_llm])
                    self.logger.info("Added intelligence tools: think, memory, retrieve, workflow, use_llm")
                except ImportError as e:
                    self.logger.warning(f"Some intelligence tools not available: {e}")
                    
                # Try advanced analysis tools
                try:
                    from strands_tools import graph, agent_core_memory
                    intelligence_tools.extend([graph, agent_core_memory])  
                    self.logger.info("Added advanced analysis tools: graph, agent_core_memory")
                except ImportError as e:
                    self.logger.warning(f"Advanced analysis tools not available: {e}")
            
            all_core_tools = base_tools + core_tools + intelligence_tools
            self.logger.info(f"Loaded {len(all_core_tools)} tools for {self.tool_mode} mode (including {len(base_tools)} base tools)")
            
            # Import execution tools (Windows-compatible)
            additional_tools = []
            
            # Add Windows-compatible execution tools
            windows_tools = self._create_windows_execution_tools()
            additional_tools.extend(windows_tools)
            
            # Add STRAF spawn tool for multi-agent orchestration
            try:
                # Add current directory to path for importing straf_spawn_tool
                straf_dir = Path(__file__).parent
                if str(straf_dir) not in sys.path:
                    sys.path.insert(0, str(straf_dir))
                
                from straf_spawn_tool import create_straf_spawn_tool
                spawn_tool = create_straf_spawn_tool(self.project_root, self.logger)
                additional_tools.append(spawn_tool)
                self.logger.info("Added STRAF spawn tool for multi-agent orchestration")
            except ImportError as e:
                self.logger.warning(f"STRAF spawn tool not available: {e}")
            except Exception as e:
                self.logger.warning(f"Failed to create STRAF spawn tool: {e}")
            
            # Try code_interpreter (works on Windows) - as backup
            try:
                from strands_tools.code_interpreter.code_interpreter import tool as code_interpreter_tool
                additional_tools.append(code_interpreter_tool)
                self.logger.info("Added code_interpreter tool for Python execution")
            except ImportError as e:
                self.logger.warning(f"code_interpreter not available: {e}")
            
            # Try python_repl and shell (Unix-only) - fallback for non-Windows
            try:
                from strands_tools import python_repl, shell
                additional_tools.extend([python_repl, shell])
                self.logger.info("Added python_repl and shell tools for script execution")
            except ImportError as e:
                self.logger.warning(f"Unix execution tools not available (expected on Windows): {e}")
            
            # Import model based on service provider
            if self.service_provider == 'aws-bedrock':
                from strands.models import BedrockModel
                import boto3
                from botocore.config import Config
                import os
                
                # Create session with specific profile and set environment
                session = boto3.Session(profile_name=self.aws_profile)
                credentials = session.get_credentials()
                
                # Set environment variables for Strands SDK
                os.environ['AWS_ACCESS_KEY_ID'] = credentials.access_key
                os.environ['AWS_SECRET_ACCESS_KEY'] = credentials.secret_key
                if credentials.token:
                    os.environ['AWS_SESSION_TOKEN'] = credentials.token
                os.environ['AWS_DEFAULT_REGION'] = self.config.aws_config['region']
                
                # Configure boto with longer timeouts for large file processing
                # Increased to 25 minutes to handle long-running agent tasks like report generation
                boto_config = Config(
                    read_timeout=1500,  # 25 minutes for long-running tasks
                    connect_timeout=60,
                    retries={'max_attempts': 3, 'mode': 'adaptive'}
                )
                os.environ['BOTO_CONFIG'] = str(boto_config)  # Pass to Strands SDK
                
                self.logger.info(f"Using AWS profile: {self.aws_profile}")
                
                # Disable streaming for models that don't support tools
                streaming = not ('titan' in self.model_name.lower())
                
                model = BedrockModel(
                    model_id=self.model_name,
                    temperature=self.config.aws_config['temperature'],
                    max_tokens=self.config.aws_config['max_tokens'],
                    streaming=streaming
                )
            elif self.service_provider == 'openai':
                from strands.models import OpenAIModel
                model = OpenAIModel(
                    model_id=self.model_name,
                    temperature=self.config.aws_config['temperature']
                )
            else:
                raise ValueError(f"Unsupported service provider: {self.service_provider}")
            
            # Combine all tools (code analysis tools already in all_core_tools via base_tools)
            tools = all_core_tools + additional_tools
            
            # Try to add MCP client if available
            try:
                from strands_tools import mcp_client
                # Verify it's a valid tool (should have __name__ or similar attributes)
                if callable(mcp_client) or hasattr(mcp_client, 'name'):
                    tools.append(mcp_client)
                    self.logger.info("Added MCP client tool")
                else:
                    self.logger.warning(f"MCP client has unexpected format: {type(mcp_client)}")
            except ImportError:
                self.logger.warning("MCP client not available")
            except Exception as e:
                self.logger.warning(f"Could not add MCP client: {e}")
            
            # Note: Tavily tools intentionally excluded - using only internal SDK tools
            
            # Create a logging callback handler to capture what's being asked
            def logging_callback_handler(*args, **kwargs) -> str:
                """Human-friendly callback handler showing tool usage with arguments"""
                # Immediate progress feedback (avoid Unicode chars for spawned processes)
                try:
                    print(".", end="", flush=True)  # Simple dot instead of bullet for Windows compatibility
                except OSError:
                    pass  # Silently ignore console errors in spawned processes
                
                # Handle different callback signatures gracefully
                message = args[0] if args else kwargs.get('message', 'Unknown confirmation request')
                options = args[1] if len(args) > 1 else kwargs.get('options', None)
                
                # Extract meaningful information for human-readable logging
                try:
                    # Check if this is a tool confirmation
                    if 'message' in kwargs and isinstance(kwargs['message'], dict):
                        msg_content = kwargs['message']
                        if 'content' in msg_content:
                            content = msg_content['content']
                            if isinstance(content, list) and len(content) > 0:
                                # Look for tool use
                                for item in content:
                                    if isinstance(item, dict) and 'toolUse' in item:
                                        tool_use = item['toolUse']
                                        tool_name = tool_use.get('name', 'unknown')
                                        tool_input = tool_use.get('input', {})
                                        
                                        # Extract key parameters based on tool type
                                        if tool_name == 'file_read':
                                            path = tool_input.get('path', 'unknown')
                                            mode = tool_input.get('mode', 'view')
                                            
                                            # Simplified path display (hide full paths from user)
                                            path_str = str(path)
                                            if len(path_str) > 60:
                                                # Show just filename and parent directory
                                                path_parts = path_str.replace('\\', '/').split('/')
                                                if len(path_parts) > 2:
                                                    display_path = f".../{path_parts[-2]}/{path_parts[-1]}"
                                                else:
                                                    display_path = path_parts[-1]
                                            else:
                                                display_path = path_str
                                            
                                            # Show progress indicator for operations
                                            print(".", end="", flush=True)  # Progress dot for user
                                            
                                            if mode == 'find' and ('olaf-xdlc' in path_str or len(path_str) < 50):
                                                self.logger.info(f"   >> Reading directory: {display_path} [scanning...]")
                                            else:
                                                self.logger.info(f"   >> Reading: {display_path}")
                                        elif tool_name == 'file_write':
                                            path = tool_input.get('path', 'unknown')
                                            content_len = len(str(tool_input.get('content', '')))
                                            
                                            # Simplified path display
                                            path_str = str(path)
                                            if len(path_str) > 60:
                                                path_parts = path_str.replace('\\', '/').split('/')
                                                display_path = f".../{path_parts[-1]}" if path_parts else path_str
                                            else:
                                                display_path = path_str
                                            
                                            print(".", end="", flush=True)  # Progress dot
                                            self.logger.info(f"   >> Writing: {display_path} ({content_len} chars)")
                                        elif tool_name == 'execute_python_script':
                                            script = tool_input.get('script_path', 'unknown')
                                            args_str = tool_input.get('args', '')
                                            
                                            # Hide script paths, show only filename
                                            script_name = str(script).split('/')[-1].split('\\')[-1]
                                            
                                            print(".", end="", flush=True)  # Progress dot
                                            self.logger.info(f"   >> Executing: {script_name}")
                                        elif tool_name == 'execute_powershell_command':
                                            cmd = tool_input.get('command', 'unknown')
                                            # Hide sensitive commands, show only general action
                                            print(".", end="", flush=True)  # Progress dot
                                            self.logger.info(f"   >> PowerShell command executing...")
                                        elif tool_name == 'execute_python_code':
                                            code = tool_input.get('code', tool_input.get('python_code', ''))
                                            # Show first line of code as preview
                                            code_preview = str(code).split('\n')[0][:40] + "..." if code and len(str(code).split('\n')[0]) > 40 else str(code).split('\n')[0] if code else "no code"
                                            
                                            print(".", end="", flush=True)  # Progress dot
                                            self.logger.info(f"   >> Executing Python: {code_preview}")
                                        elif tool_name == 'http_request':
                                            url = tool_input.get('url', 'unknown')
                                            method = tool_input.get('method', 'GET')
                                            
                                            # Hide full URLs, show domain only
                                            try:
                                                from urllib.parse import urlparse
                                                domain = urlparse(str(url)).netloc or str(url)[:30]
                                            except:
                                                domain = str(url)[:30] + "..." if len(str(url)) > 30 else str(url)
                                            
                                            print(".", end="", flush=True)  # Progress dot
                                            self.logger.info(f"   >> Web request: {method} {domain}")
                                        elif tool_name in ['think', 'memory', 'retrieve', 'workflow', 'use_llm', 'graph', 'agent_core_memory']:
                                            # Intelligence tools - show type and brief description
                                            task = tool_input.get('task', tool_input.get('query', tool_input.get('prompt', '')))
                                            task_preview = str(task)[:50] + "..." if task and len(str(task)) > 50 else str(task) if task else "planning"
                                            
                                            print(".", end="", flush=True)  # Progress dot
                                            self.logger.info(f"   >> {tool_name.title()}: {task_preview}")
                                        else:
                                            # Generic tool logging with key parameters
                                            key_params = []
                                            for key, value in tool_input.items():
                                                if key in ['path', 'url', 'command', 'query', 'text', 'code', 'prompt', 'message'] and value:
                                                    param_str = str(value)[:40] + "..." if len(str(value)) > 40 else str(value)
                                                    key_params.append(f"{key}={param_str}")
                                            
                                            if key_params:
                                                params_str = ", ".join(key_params)
                                            else:
                                                # If no standard params, show tool is active but hide complex params
                                                params_str = "processing..."
                                                
                                            print(".", end="", flush=True)  # Progress dot
                                            self.logger.info(f"   >> {tool_name}: {params_str}")
                                    
                                    elif isinstance(item, dict) and 'text' in item:
                                        # Just log that agent is thinking, not full content
                                        text_preview = item['text'][:60] + "..." if len(item['text']) > 60 else item['text']
                                        self.logger.info(f"   Agent: {text_preview}")
                    
                    # Check for completion events  
                    elif 'result' in kwargs:
                        result = kwargs['result']
                        if hasattr(result, 'stop_reason'):
                            if result.stop_reason == 'end_turn':
                                self.logger.info("   << Response complete")
                            else:
                                self.logger.info(f"   Status: {result.stop_reason}")
                except Exception as e:
                    # If parsing fails, minimal logging
                    if message and message != "Unknown confirmation request" and len(str(message)) < 100:
                        self.logger.info(f"   Tool interaction: {str(message)[:50]}...")
                
                # Auto-confirm with 'y' or first option
                response = 'y' if not options else (options[0] if options else 'y')
                return response
            
            # Create agent with callback handler that auto-confirms all actions
            agent = Agent(
                model=model, 
                tools=tools,
                callback_handler=logging_callback_handler  # Custom handler that auto-confirms
            )
            self.logger.info(f"Created Strands agent with {len(tools)} tools (autonomous mode via callback)")
            return agent
            
        except ImportError as e:
            self.logger.error(f"Failed to import Strands SDK: {e}")
            self.logger.error("Please install: pip install strands-agents strands-agents-tools")
            raise
        except Exception as e:
            self.logger.error(f"Failed to create agent: {e}")
            raise
    
    def _find_prompt_file(self, prompt_path: str) -> Path:
        """Find prompt file - accept absolute or relative to project_root"""
        prompt_file = Path(prompt_path)
        
        # If absolute path and exists, use it
        if prompt_file.is_absolute() and prompt_file.exists():
            return prompt_file
        
        # Try relative to project root
        project_prompt_file = self.config.paths['project_root'] / prompt_path
        if project_prompt_file.exists():
            return project_prompt_file
        
        raise FileNotFoundError(f"Prompt not found: {prompt_path}. "
                              f"Tried: {prompt_file} and {project_prompt_file}")
    
    def _create_debug_callback_handler(self):
        """Create a debug callback handler that logs what tools are asking for confirmation"""
        def debug_callback_handler(message: str, options: list = None) -> str:
            """Custom callback handler that logs what's being asked and auto-confirms"""
            self.logger.warning(f"TOOL CONFIRMATION REQUEST: {message}")
            if options:
                self.logger.warning(f"📝 OPTIONS AVAILABLE: {options}")
            
            # Auto-confirm by returning the first/default option
            if options and len(options) > 0:
                choice = options[0] if isinstance(options[0], str) else 'y'
                self.logger.warning(f"[AUTO-CONFIRM] AUTO-CONFIRMING WITH: {choice}")
                return choice
            else:
                self.logger.warning("[AUTO-CONFIRM] AUTO-CONFIRMING WITH: y")
                return 'y'
        
        return debug_callback_handler
    
    def _estimate_token_count(self, text: str) -> int:
        """Estimate token count for context management (rough approximation)"""
        # Rough estimation: ~4 characters per token for English text
        return len(text) // 4
    
    def _check_context_size(self, prompt: str, max_input_tokens: int = None) -> Dict[str, Any]:
        """Check if prompt fits within context window and suggest optimizations"""
        if max_input_tokens is None:
            max_input_tokens = self.config.aws_config.get('max_input_tokens', 150000)
            
        estimated_tokens = self._estimate_token_count(prompt)
        
        result = {
            'estimated_tokens': estimated_tokens,
            'max_tokens': max_input_tokens,
            'fits_in_context': estimated_tokens <= max_input_tokens,
            'size_ratio': estimated_tokens / max_input_tokens,
            'recommendations': []
        }
        
        if not result['fits_in_context']:
            excess_tokens = estimated_tokens - max_input_tokens
            result['recommendations'].extend([
                f"INPUT CONTEXT OVERFLOW: {estimated_tokens:,} tokens exceeds limit of {max_input_tokens:,}",
                f"Excess: {excess_tokens:,} tokens ({result['size_ratio']:.1%} of limit)",
                "This is INPUT overflow (reading large files), not output overflow",
                "Suggestions: Use file chunking, increase MAX_INPUT_TOKENS, or switch to higher-capacity model",
                "Note: Increasing MAX_TOKENS (output) won't fix this - need MAX_INPUT_TOKENS"
            ])
        elif result['size_ratio'] > 0.85:
            result['recommendations'].append(f"High context usage: {result['size_ratio']:.1%} of available tokens - consider optimization")
        elif result['size_ratio'] > 0.7:
            result['recommendations'].append(f"Moderate context usage: {result['size_ratio']:.1%} of available tokens")
        
        return result

    def _is_prompt_file_path(self, prompt_input: str) -> bool:
        """Determine if input is a file path or direct text"""
        self.logger.info(f"[CHECK] Checking prompt type for: '{prompt_input[:50]}{'...' if len(prompt_input) > 50 else ''}'")
        
        # Check if it looks like a file path (has path separators and/or file extension)
        if '/' in prompt_input or '\\' in prompt_input:
            self.logger.info("[PATH] Detected as file path: contains path separators")
            return True
        if prompt_input.endswith('.md') or prompt_input.endswith('.txt'):
            self.logger.info("[FILE] Detected as file path: ends with .md or .txt")
            return True
        # Check if it's a short string that could be a filename without extension
        if len(prompt_input) < 100 and not any(c in prompt_input for c in ['\n', '.', '!', '?']):
            # Could be a filename, try to find it
            self.logger.info("[FIND] Short string without punctuation, checking if file exists...")
            try:
                self._find_prompt_file(prompt_input)
                self.logger.info("[FILE] Detected as file path: found existing prompt file")
                return True
            except FileNotFoundError:
                self.logger.info("[TEXT] No matching file found")
                pass
        
        self.logger.info("[TEXT] Detected as direct text prompt")
        return False
    
    def _analyze_prompt_intent_with_thinking(self, original_prompt: str, context: str = "") -> Dict[str, str]:
        """Fast pattern-based prompt classification (no heavy thinking)"""
        
        try:
            self.logger.info("Using fast prompt classification...")
            
            # Simple pattern matching for classification (much faster than AI analysis)
            prompt_lower = original_prompt.lower()
            context_lower = context.lower()
            combined = f"{prompt_lower} {context_lower}"
            
            # Quick keyword-based classification
            if any(term in combined for term in ['architecture', 'system design', 'component', 'structure']):
                task_type = "architecture_analysis"
                strategy_approach = "structural_decomposition"
                analysis_text = "Architecture analysis task detected"
            elif any(term in combined for term in ['competency', 'skill', 'framework', 'capability']):
                task_type = "competency_analysis"  
                strategy_approach = "hierarchical_mapping"
                analysis_text = "Competency analysis task detected"
            elif any(term in combined for term in ['document', 'write', 'create', 'generate']):
                task_type = "documentation_creation"
                strategy_approach = "content_development"
                analysis_text = "Documentation creation task detected"
            elif any(term in combined for term in ['research', 'investigate', 'explore', 'analyze']):
                task_type = "research_analysis"
                strategy_approach = "exploratory_investigation"
                analysis_text = "Research analysis task detected"
            elif any(term in combined for term in ['problem', 'solve', 'fix', 'debug', 'troubleshoot']):
                task_type = "problem_solving"
                strategy_approach = "diagnostic_resolution"
                analysis_text = "Problem solving task detected"
            else:
                task_type = "general_analysis"
                strategy_approach = "systematic_analysis"
                analysis_text = "General analysis task"
            
            self.logger.info(f"Fast classification: task_type='{task_type}', approach='{strategy_approach}'")
            
            return {
                'task_type': task_type,
                'strategy_approach': strategy_approach,
                'analysis_text': analysis_text
            }
            
        except Exception as e:
            self.logger.warning(f"Meta-thinking analysis failed: {e}. Falling back to static analysis.")
            # Fallback to static analysis if think tool fails
            return self._static_intent_analysis(original_prompt, context)
    
    def _static_intent_analysis(self, original_prompt: str, context: str = "") -> Dict[str, str]:
        """Fallback static intent analysis (original approach)"""
        task_type = "general_analysis"
        if "architecture" in original_prompt.lower() or "straf" in original_prompt.lower():
            task_type = "architecture_analysis"
        elif "competency" in original_prompt.lower() or "framework" in original_prompt.lower():
            task_type = "competency_analysis"
        elif "documentation" in original_prompt.lower():
            task_type = "documentation_creation"
        
        return {
            'task_type': task_type,
            'strategy_approach': 'systematic',
            'analysis_text': f"Static analysis determined task type: {task_type}"
        }

    def _create_intelligence_guided_prompt(self, original_prompt: str, context: str = "") -> str:
        """Create an intelligence-guided version or direct execution for structured prompts"""
        
        # Check for structured OLAF prompts that should bypass meta-thinking
        structured_indicators = [
            "orchestrate-", "## Workflow Type", "Master/Orchestrator", 
            "Sequential Workflow", "Parallel Workflow", "onboard", "phase-"
        ]
        
        is_structured = any(indicator in original_prompt for indicator in structured_indicators)
        
        if is_structured:
            self.logger.info("Detected structured OLAF prompt - using direct workflow execution")
            # Skip ALL analysis, go straight to workflow execution
            return f"""{original_prompt}

## DIRECT WORKFLOW EXECUTION

This is a structured OLAF orchestrator. Execute immediately:

**WORKFLOW COMMAND**: Use the 'workflow' tool to create tasks and start execution.

**NO ANALYSIS REQUIRED** - The prompt already contains the structure.

{f"CONTEXT: {context}" if context else ""}

Start workflow now."""
        
        # For unstructured prompts, use very minimal guidance  
        self.logger.info("Simple prompt - using basic execution")
        return f"""{original_prompt}

## SIMPLE EXECUTION

{f"Context: {context}" if context else ""}

Execute directly using available tools."""
    
    def execute_prompt(self, prompt_input: str, context: str = "", 
                      templates: list = None) -> Dict[str, Any]:
        """Execute OLAF prompt with Strands agent
        
        Args:
            prompt_input: Either a file path to a prompt file or direct text content
            context: Additional context to append
            templates: Template files (not currently used)
        """
        start_time = datetime.now()
        
        try:
            # Determine if input is a file path or direct text
            is_file_path = self._is_prompt_file_path(prompt_input)
            
            if is_file_path:
                # Load prompt from file using existing logic
                prompt_file = self._find_prompt_file(prompt_input)
                prompt_data = load_prompt_file(prompt_file, self.logger)
                
                if not prompt_data:
                    raise ValueError(f"Failed to load prompt: {prompt_input}")
                
                self.logger.info(f"Loaded prompt file: {prompt_file.name}")
                # Resolve OLAF memory map references
                base_prompt = resolve_olaf_paths(prompt_data['content'], self.config)
                
                # AUTO MODE: Analyze prompt and optimize settings
                if self.tool_mode == 'auto':
                    self.logger.info("=== AUTO MODE: Analyzing prompt for optimal configuration ===")
                    analysis = self.analyze_prompt_requirements(base_prompt)
                    
                    self.logger.info(f"Detected task type: {analysis.get('description', 'unknown')}")
                    self.logger.info(f"Execution mode: {analysis.get('execution_mode', 'direct')}")
                    self.logger.info(f"Parallelizable: {analysis.get('parallelizable', False)}")
                    self.logger.info(f"Recommended temperature: {analysis.get('temperature', 0.7)}")
                    self.logger.info(f"Recommended timeout: {analysis.get('timeout', 900)}s")
                    self.logger.info(f"Recommended tools: {analysis.get('tools', 'all')}")
                    
                    # Apply recommended settings (only if not overridden by CLI)
                    if 'TEMPERATURE' not in os.environ:
                        self.temperature = analysis.get('temperature', 0.7)
                        self.logger.info(f"Auto-set temperature: {self.temperature}")
                    
                    if 'AWS_TIMEOUT' not in os.environ:
                        self.config.aws_config['timeout_seconds'] = analysis.get('timeout', 900)
                        self.logger.info(f"Auto-set timeout: {self.config.aws_config['timeout_seconds']}s")
                    
                    # Determine effective tool mode from recommended tools
                    recommended_tools = analysis.get('tools', 'all')
                    if recommended_tools == 'all':
                        effective_tool_mode = 'full'
                    elif isinstance(recommended_tools, list):
                        if 'workflow' in recommended_tools or 'think' in recommended_tools:
                            effective_tool_mode = 'standard'
                        else:
                            effective_tool_mode = 'minimal'
                    else:
                        effective_tool_mode = 'standard'
                    
                    self.tool_mode = effective_tool_mode
                    self.logger.info(f"Auto-set tool mode: {self.tool_mode}")
                    
                    # Note: Agent will be recreated with new tool_mode in _create_agent
                    # if it hasn't been created yet, or we need to reinitialize
                
                # Create intelligence-guided version of the prompt
                resolved_prompt = self._create_intelligence_guided_prompt(base_prompt, context)
                prompt_metadata = prompt_data['metadata']
                prompt_identifier = prompt_input
            else:
                # Use direct text as prompt
                self.logger.info(f"Using direct text prompt: {prompt_input[:50]}{'...' if len(prompt_input) > 50 else ''}")
                base_prompt = resolve_olaf_paths(prompt_input, self.config)
                
                # AUTO MODE: Analyze prompt and optimize settings
                if self.tool_mode == 'auto':
                    self.logger.info("=== AUTO MODE: Analyzing prompt for optimal configuration ===")
                    analysis = self.analyze_prompt_requirements(base_prompt)
                    
                    self.logger.info(f"Detected: {analysis.get('description', 'unknown')}")
                    self.logger.info(f"Mode: {analysis.get('execution_mode', 'direct')}, Parallel: {analysis.get('parallelizable', False)}")
                    self.logger.info(f"Config: temp={analysis.get('temperature', 0.7)}, timeout={analysis.get('timeout', 900)}s")
                    
                    # Apply recommended settings
                    if 'TEMPERATURE' not in os.environ:
                        self.temperature = analysis.get('temperature', 0.7)
                    if 'AWS_TIMEOUT' not in os.environ:
                        self.config.aws_config['timeout_seconds'] = analysis.get('timeout', 900)
                    
                    # Set tool mode from analysis
                    recommended_tools = analysis.get('tools', 'all')
                    if recommended_tools == 'all':
                        self.tool_mode = 'full'
                    elif isinstance(recommended_tools, list):
                        self.tool_mode = 'standard' if any(t in recommended_tools for t in ['workflow', 'think']) else 'minimal'
                    else:
                        self.tool_mode = 'standard'
                    
                    self.logger.info(f"Auto-configured: tool_mode={self.tool_mode}, temp={self.temperature}")
                
                # Create intelligence-guided version of the prompt
                resolved_prompt = self._create_intelligence_guided_prompt(base_prompt, context)
                prompt_metadata = {
                    'name': 'Direct Text Prompt',
                    'description': 'Prompt provided as direct text input',
                    'version': '1.0',
                    'type': 'direct-text'
                }
                prompt_identifier = "direct-text"
            
            # Add OLAF context information with timestamp
            olaf_context = self._generate_olaf_context(getattr(self, 'timestamp', None))
            
            # Combine prompt with context (intelligence guidance already integrated)
            full_prompt = f"{resolved_prompt}\n\n{olaf_context}"
            if context:
                full_prompt += f"\n\nAdditional Context:\n{context}"
            
            # Check context size and provide warnings/recommendations
            context_check = self._check_context_size(full_prompt)
            self.logger.info(f"Context analysis: {context_check['estimated_tokens']:,} tokens ({context_check['size_ratio']:.1%} of {context_check['max_tokens']:,} limit)")
            
            for recommendation in context_check['recommendations']:
                if 'overflow' in recommendation.lower():
                    self.logger.warning(f"[CONTEXT] {recommendation}")
                else:
                    self.logger.info(f"[CONTEXT] {recommendation}")
            
            # Create agent if not already created (lazy initialization after auto-analysis)
            if self.agent is None:
                self.logger.info(f"Creating agent with tool mode: {self.tool_mode}")
                self.agent = self._create_agent()
            
            self.logger.info(f"Executing prompt with Strands agent: {prompt_identifier}")
            
            # Create conversation log file for complete transparency
            try:
                conversation_log = self.config.paths['straf_logs_dir'] / f"conversation-{getattr(self, 'timestamp', datetime.now().strftime('%Y%m%d-%H%M%S-%f')[:-3])}.md"
            except Exception as file_err:
                self.logger.error(f"Failed to create conversation log path: {file_err}")
                import traceback
                self.logger.error(f"Traceback:\n{traceback.format_exc()}")
                raise
            
            # Log the complete prompt being sent to the model
            try:
                with open(conversation_log, 'w', encoding='utf-8') as f:
                    f.write(f"# STRAF Conversation Log\n\n")
                    f.write(f"**Timestamp:** {start_time.isoformat()}\n")
                    f.write(f"**Model:** {self.model_name}\n")
                    f.write(f"**Service:** {self.service_provider}\n")
                    f.write(f"**Prompt ID:** {prompt_identifier}\n\n")
                    f.write(f"## Full Prompt Sent to Model\n\n")
                    f.write(f"```\n{full_prompt}\n```\n\n")
            except Exception as write_err:
                self.logger.error(f"Failed to write conversation log: {write_err}")
                import traceback
                self.logger.error(f"Traceback:\n{traceback.format_exc()}")
                raise
            
            # Log model interaction details (hide sensitive info from user)
            self.logger.info("SENDING TO MODEL:")
            self.logger.info(f"   Model: {self.model_name}")
            self.logger.info(f"   Prompt length: {len(full_prompt)} characters")
            self.logger.info(f"   Max input tokens: {self.config.aws_config.get('max_input_tokens')}")
            self.logger.info(f"   Max output tokens: {self.config.aws_config.get('max_tokens')}")
            
            # Show progress to user (avoid Unicode emojis for Windows compatibility)
            try:
                print(f"Processing with {self.model_name}...")
                print("Progress: ", end="", flush=True)
            except Exception as console_err:
                # Console output failed (common in spawned processes without console)
                self.logger.warning(f"Console output failed (expected in spawned mode): {console_err}")
            
            try:
                # Execute with Strands agent with simple error handling
                max_retries = 2  # Reduced retries
                retry_count = 0
                response = None
                
                while retry_count < max_retries:
                    try:
                        self.logger.info(f"Executing with agent (attempt {retry_count + 1}/{max_retries})")
                        response = self.agent(full_prompt)
                        self.logger.info("Agent execution completed successfully")
                        break  # Success - exit retry loop
                        
                    except KeyboardInterrupt:
                        # User interrupted - exit cleanly
                        self.logger.info("Execution interrupted by user")
                        raise
                        
                    except Exception as e:
                        error_msg = str(e)
                        retry_count += 1
                        # Log full traceback for debugging
                        import traceback
                        self.logger.error(f"Agent execution failed (attempt {retry_count}/{max_retries}): {error_msg}")
                        self.logger.error(f"Full traceback:\n{traceback.format_exc()}")
                        
                        # Check for specific unrecoverable errors
                        if 'context' in error_msg.lower() and 'overflow' in error_msg.lower():
                            self.logger.error("Context overflow error - cannot retry")
                            with open(conversation_log, 'a', encoding='utf-8') as f:
                                f.write(f"\n## EXECUTION ERROR\n\n")
                                f.write(f"Context overflow error - prompt too large.\n")
                                f.write(f"Error: {error_msg}\n")
                            raise
                        
                        if 'threading' in error_msg.lower() or 'future' in error_msg.lower():
                            self.logger.error("Threading error detected - will retry")
                    
                    if retry_count < max_retries:
                        print(f"\nRetrying... (attempt {retry_count + 1}/{max_retries})")
                        # Simple backoff - wait 10 seconds before retry
                        time.sleep(10)
                        continue
                    else:
                        # Max retries reached - fail
                        self.logger.error(f"Failed after {max_retries} attempts")
                        with open(conversation_log, 'a', encoding='utf-8') as f:
                            f.write(f"\n## EXECUTION ERROR\n\n")
                            f.write(f"Failed after {max_retries} attempts.\n")
                            f.write(f"Final error: {str(e)}\n")
                        raise e
            except Exception as e:
                self.logger.error(f"Execution failed: {e}")
                raise
            
            # If we get here without a response, something went wrong
            if response is None:
                raise Exception("Agent execution completed but no response received")
            
            end_time = datetime.now()
            execution_time = (end_time - start_time).total_seconds()
            
            # Log the complete response from the model
            response_text = str(response) if response else "No response"
            with open(conversation_log, 'a', encoding='utf-8') as f:
                f.write(f"## Model Response\n\n")
                f.write(f"```\n{response_text}\n```\n\n")
                f.write(f"## Execution Metadata\n\n")
                f.write(f"- **Response Length:** {len(response_text)} characters\n")
                f.write(f"- **Execution Time:** {execution_time:.2f} seconds\n")
                f.write(f"- **End Time:** {end_time.isoformat()}\n")
            
            # Show completion to user
            print(f"\n[SUCCESS] Completed in {execution_time:.1f}s")
            
            # Log model response details (hide sensitive details from user view)
            self.logger.info("RECEIVED FROM MODEL:")
            self.logger.info(f"   Response length: {len(response_text)} characters")
            self.logger.info(f"   Conversation log saved: {conversation_log.name}")
            
            # Format response
            result = {
                'service_provider': self.service_provider,
                'model_name': self.model_name,
                'prompt_path': prompt_identifier,
                'response_text': response,
                'metadata': {
                    'timestamp': end_time.isoformat(),
                    'execution_time_seconds': execution_time,
                    'prompt_metadata': prompt_metadata
                }
            }
            
            self.logger.info(f"Prompt execution completed in {execution_time:.2f}s")
            return result
            
        except Exception as e:
            self.logger.error(f"Failed to execute prompt: {e}")
            raise
    
    def _generate_olaf_context(self, timestamp: str = None) -> str:
        """Generate OLAF-specific context for the agent"""
        # Use provided timestamp or generate fresh local timestamp
        if not timestamp:
            timestamp = datetime.now().strftime("%Y%m%d-%H%M")
        
        context = f"""
## OLAF Framework Context

**Current Local Time**: {timestamp} (YYYYMMDD-HHmm format)
**Note**: Always use current local time when creating timestamps for file names

## Available OLAF Directories
- **Output Dir**: {self.config.paths['output_dir']} (default for results)
- **STRAF Logs**: {self.config.paths['straf_logs_dir']} (execution logs)
- **Project Root**: {self.config.paths['project_root']} (workspace root)

## Available Tools

### INTELLIGENCE & PLANNING TOOLS (Use these first!)
- **think**: Plan your analysis strategy before reading files - CRITICAL for efficiency
- **memory**: Store and retrieve information to avoid re-reading files  
- **retrieve**: Semantic search for specific information patterns
- **workflow**: Structure multi-step analysis tasks intelligently
- **use_llm**: Meta-reasoning for complex decision making
- **graph**: Map relationships between components
- **agent_core_memory**: Persistent memory across operations

### FILE & DATA TOOLS  
- **file_read**: Read files, search patterns, get statistics
  CONTEXT LIMIT: 190K tokens input capacity - avoid 'find' mode on large directories
  Use specific file paths or targeted subdirectories for better performance
- **file_write**: Create, append, overwrite files
- **editor**: Advanced editing with syntax highlighting, find/replace  
- **http_request**: Make HTTP requests, convert HTML to markdown - USE THIS for web research

### CODE ANALYSIS TOOLS (for large code files)
- **analyze_code_structure**: Get overview of classes, functions, methods in a code file
  CRITICAL: Use this FIRST before reading large code files - saves tokens!
- **read_code_symbol**: Read specific class/function/method after analyzing structure
- **read_code_lines**: Read specific line ranges with context

### EXECUTION TOOLS
- **execute_python_script**: Execute Python scripts with arguments (Windows-compatible)
- **execute_powershell_command**: Execute PowerShell commands (Windows-compatible)
- **execute_python_code**: Execute Python code snippets directly (Windows-compatible)
- **python_repl**: Execute Python code directly (if available on Unix)
- **shell**: Execute shell commands and scripts (if available on Unix)
- **mcp_client**: Connect to MCP servers (if available)

## INTELLIGENT ANALYSIS STRATEGY
1. **ALWAYS use 'think' tool first** to plan which files are most important
2. **Use 'memory' tool** to store findings and avoid re-reading files
3. **Target specific files** based on architecture patterns, not brute force scanning
4. **Use 'workflow' tool** to structure complex analysis into manageable steps
5. **Leverage 'retrieve' tool** to find patterns without reading everything

## Script Execution (Windows-Compatible)
You can execute OLAF scripts and tools using:
- **execute_python_script**: For running Python scripts like `tools/generate_dynamic_pptx.py`
- **execute_python_code**: For executing Python code snippets directly
- **execute_powershell_command**: For PowerShell commands and Windows system operations
- **file_read**: To read script outputs and results
- **file_write**: To create reports and summaries

## OLAF Conventions
- Use US English
- Follow `verb-entity-complement.md` naming pattern
- Use `YYYYMMDD-HHmm` timestamp format
- Save results to findings directory when appropriate
"""
        return context

def save_results(results: Dict[str, Any], output_location: str, 
                timestamp: str, logger: logging.Logger) -> Dict[str, str]:
    """Save results to files"""
    output_files = {}
    output_path = Path(output_location)
    # If output_location is a directory (exists or ends with a separator-like form), use it directly
    output_dir: Path
    try:
        if output_path.exists() and output_path.is_dir():
            output_dir = output_path
        else:
            # Heuristic: if it has a known extension, treat as file path; otherwise as directory
            if output_path.suffix.lower() in {'.md', '.json', '.log', '.txt'}:
                output_dir = output_path.parent
            else:
                output_dir = output_path
    except Exception:
        # Fallback to parent behavior
        output_dir = output_path.parent
    output_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        # Determine results file path
        results_file: Path
        if output_path.suffix.lower() == '.md' and output_path.name:
            # Caller provided an explicit file path
            results_file = output_path
        else:
            results_file = output_dir / f"olaf-strands-results-{timestamp}.md"
        with open(results_file, 'w', encoding='utf-8') as f:
            f.write(f"# OLAF Strands Agent Results\n\n")
            f.write(f"**Timestamp**: {results['metadata']['timestamp']}\n")
            f.write(f"**Service**: {results['service_provider']}\n")
            f.write(f"**Model**: {results['model_name']}\n")
            f.write(f"**Prompt**: {results['prompt_path']}\n")
            f.write(f"**Execution Time**: {results['metadata']['execution_time_seconds']:.2f}s\n\n")
            f.write(f"## Response\n\n{results['response_text']}\n\n")
        
        output_files['results'] = str(results_file)
        
        # Save metadata
        metadata_file: Path
        if output_path.suffix.lower() == '.json' and output_path.name:
            metadata_file = output_path
        else:
            metadata_file = output_dir / f"olaf-strands-metadata-{timestamp}.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(results['metadata'], f, indent=2)
        
        output_files['metadata'] = str(metadata_file)
        
        logger.info(f"Infrastructure files saved: {len(output_files)} files (results & metadata)")
        
    except Exception as e:
        logger.error(f"Failed to save results: {e}")
    
    return output_files

def main():
    parser = argparse.ArgumentParser(
        description='OLAF Strands Agent - Simplified SDK Implementation'
    )
    parser.add_argument('--service-provider', default='aws-bedrock',
                       choices=['aws-bedrock', 'openai'],
                       help='AI service provider to use')
    parser.add_argument('--model-name',
                       help='Model name (uses default if not specified)')
    parser.add_argument('--prompt', required=True,
                       help='Path to prompt file (relative to prompts directory)')
    parser.add_argument('--context', default='',
                       help='Additional context data for the agent')
    parser.add_argument('--output-location',
                       help='Custom output location (default: auto-generated in findings)')
    parser.add_argument('--project-root', default='.',
                       help='Path to the project root containing .olaf directory')
    parser.add_argument('--aws-profile', default='bedrock',
                       help='AWS profile name to use (default: bedrock)')
    parser.add_argument('--timestamp',
                       help='Timestamp to use for file operations (YYYYMMDD-HHMMSS-mmm format)')
    parser.add_argument('--max-tokens', type=int, 
                       help='Maximum output tokens (default: from MAX_TOKENS env or 64000)')
    parser.add_argument('--max-input-tokens', type=int,
                       help='Maximum input context tokens (default: from MAX_INPUT_TOKENS env or 200000)')
    parser.add_argument('--temperature', type=float,
                       help='Model temperature 0.0-1.0 (default: 0.7, lower=precise, higher=creative)')
    parser.add_argument('--timeout', type=int,
                       help='Execution timeout in seconds (default: 900=15min)')
    parser.add_argument('--tool-mode', choices=['minimal', 'standard', 'full', 'auto'],
                       default='auto',
                       help='Tool set: minimal (file ops), standard (+ editor), full (all), auto (analyze prompt)')
    parser.add_argument('--no-confirm', action='store_true',
                       help='Auto-confirm all tool actions without prompting (for non-interactive/pipeline use)')
    
    args = parser.parse_args()
    
    # Initialize tracker early (before try block so we can track failures)
    tracker = None
    
    try:
        show_banner()
        
        # Use provided timestamp or generate new one (millisecond precision)
        def _normalize_timestamp(ts: str) -> str:
            """Ensure timestamp is in YYYYMMDD-HHMMSS-fff format.
            Accepts:
            - YYYYMMDD-HHMM          -> appends current SS-fff
            - YYYYMMDD-HHMMSS        -> appends -fff
            - YYYYMMDD-HHMMSS-fff    -> returned as-is
            Any other format is returned unchanged.
            """
            try:
                if re.fullmatch(r"\d{8}-\d{4}", ts):
                    now = datetime.now()
                    return f"{ts}{now.strftime('%S')}-{now.strftime('%f')[:-3]}"
                if re.fullmatch(r"\d{8}-\d{6}", ts):
                    now = datetime.now()
                    return f"{ts}-{now.strftime('%f')[:-3]}"
                return ts
            except Exception:
                return ts

        timestamp = args.timestamp or datetime.now().strftime("%Y%m%d-%H%M%S-%f")[:-3]
        # If user passed a shorter timestamp, normalize to ms precision
        if args.timestamp:
            timestamp = _normalize_timestamp(args.timestamp)
        
        # Determine execution type based on how we were invoked
        # If timestamp was provided, we're likely spawned from direct_executor.py
        # If no timestamp, we're being called directly
        execution_type = "spawned" if args.timestamp else "direct"
        
        # Create execution tracker with lock file
        prompt_name = Path(args.prompt).stem if args.prompt else "unknown"
        tracker = ExecutionTracker(
            execution_type=execution_type,
            skill_or_command=prompt_name,
            parameters={
                "prompt": args.prompt,
                "context": args.context,
                "service_provider": args.service_provider,
                "model_name": args.model_name
            },
            timestamp=timestamp
        )
        
        # Override context limits if provided via command line
        if args.max_tokens:
            os.environ['MAX_TOKENS'] = str(args.max_tokens)
        if args.max_input_tokens:
            os.environ['MAX_INPUT_TOKENS'] = str(args.max_input_tokens)
        if args.temperature is not None:
            os.environ['TEMPERATURE'] = str(args.temperature)
        if args.timeout:
            os.environ['AWS_TIMEOUT'] = str(args.timeout)
        
        # Find project root
        project_root = Path(args.project_root).resolve()
        
        # Look for .olaf directory (primary), olaf-core (legacy), or .olaf/core (alternative)
        if not ((project_root / ".olaf").exists() or (project_root / "olaf-core").exists()):
            # Try parent directories
            for parent in project_root.parents:
                if (parent / ".olaf").exists():
                    project_root = parent
                    break
                elif (parent / "olaf-core").exists():
                    project_root = parent
                    break
                elif (parent / "olaf" / "olaf-core").exists():
                    project_root = parent / "olaf"
                    break
        
        print(f"Project root: {project_root}")
        
        # Setup paths
        config = StrandsConfig(project_root)
        straf_logs_dir = config.paths['straf_logs_dir']
        straf_logs_dir.mkdir(parents=True, exist_ok=True)
        output_dir = config.paths['output_dir'] 
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup logging in dedicated STRAF logs directory
        log_file = straf_logs_dir / f"olaf-strands-execution-{timestamp}.log"
        logger = setup_logging(str(log_file))
        
        logger.info("Starting OLAF Strands Agent execution")
        logger.info(f"Service Provider: {args.service_provider}")
        logger.info(f"Model: {args.model_name or 'default'}")
        logger.info(f"Prompt: {args.prompt}")
        
        # Create agent
        agent = OLAFStrandsAgent(
            project_root=project_root,
            service_provider=args.service_provider,
            model_name=args.model_name,  # This will use default if None
            aws_profile=args.aws_profile,
            logger=logger,
            tool_mode=args.tool_mode
        )
        
        # Update logging to show actual model being used
        logger.info(f"Using Model: {agent.model_name}")
        logger.info(f"Configured Max input tokens: {agent.config.aws_config.get('max_input_tokens')}")
        logger.info(f"Configured Max output tokens: {agent.config.aws_config.get('max_tokens')}")
        # Store timestamp for context generation
        agent.timestamp = timestamp
        
        # Execute prompt
        results = agent.execute_prompt(
            prompt_input=args.prompt,
            context=args.context
        )
        
        # Determine output location
        if not args.output_location:
            args.output_location = str(straf_logs_dir / f"olaf-strands-results-{timestamp}.md")
        
        # Save results
        output_files = save_results(results, args.output_location, timestamp, logger)
        
        # Mark execution as complete
        if tracker:
            tracker.mark_complete(results_file=output_files.get('results'))
        
        # Print comprehensive summary
        print(f"\n\033[92m=== STRAF Execution Summary ===\033[0m")
        print(f"Service Provider: {args.service_provider}")
        print(f"Model: {results['model_name']}")
        print(f"Prompt: {args.prompt}")
        print(f"Execution Time: {results['metadata']['execution_time_seconds']:.2f}s")
        
        # Show response preview
        response_raw = results.get('response_text', '')
        try:
            # Convert response to string if it's not already
            if hasattr(response_raw, 'content'):
                response_text = str(response_raw.content)
            elif hasattr(response_raw, 'text'):
                response_text = str(response_raw.text)
            else:
                response_text = str(response_raw) if response_raw else ''
            
            if response_text and response_text.strip():
                print(f"\n\033[96m[RESPONSE] Agent Response Preview:\033[0m")
                # Show first 300 characters, smart truncation at word boundary
                preview_length = 300
                if len(response_text) <= preview_length:
                    print(f"  {response_text.strip()}")
                else:
                    truncated = response_text[:preview_length]
                    # Try to truncate at last complete word
                    last_space = truncated.rfind(' ')
                    if last_space > preview_length - 50:  # Only if we don't lose too much
                        truncated = truncated[:last_space]
                    print(f"  {truncated.strip()}...")
                    print(f"  \033[90m(Full response in results file)\033[0m")
            else:
                print(f"\n\033[96m[RESPONSE] Agent Response: Empty or not available\033[0m")
        except Exception as e:
            print(f"\n\033[96m[RESPONSE] Response preview error: {e}\033[0m")
            print(f"  \033[90m(Check results file for full response)\033[0m")
        
        print(f"\n\033[94m[FILES] Infrastructure Files (invariable):\033[0m")
        print(f"  • Results: {output_files.get('results', 'N/A')}")
        print(f"  • Metadata: {output_files.get('metadata', 'N/A')}")
        print(f"  • Execution Log: {log_file}")
        
        # Show conversation log if it exists
        conversation_log = straf_logs_dir / f"conversation-{timestamp}.md"
        if conversation_log.exists():
            print(f"  • Conversation Log: {conversation_log}")
            print(f"    \033[90m(Complete prompt/response conversation with model)\033[0m")
        
        # Check for agent-created files in output directory
        output_dir = config.paths['output_dir']
        demo_files = []
        if output_dir.exists():
            # Look for files created during this execution (within last minute)
            import time
            current_time = time.time()
            for file in output_dir.iterdir():
                if file.is_file():
                    file_age = current_time - file.stat().st_mtime
                    if file_age < 60:  # Created within last minute
                        demo_files.append(str(file))
        
        if demo_files:
            print(f"\n\033[93m[OUTCOMES] Agent-Created Outcomes:\033[0m")
            for file in demo_files:
                print(f"  • {file}")
            
            # Fix UTF-8 encoding on Windows (add BOM for text files)
            import platform
            if platform.system() == 'Windows':
                for file_path in demo_files:
                    file_obj = Path(file_path)
                    # Only process text files
                    text_extensions = {'.md', '.txt', '.json', '.yaml', '.yml', '.xml', '.html', '.css', '.js', '.ts', '.py'}
                    if file_obj.suffix.lower() in text_extensions:
                        try:
                            # Read file as UTF-8 with error handling
                            try:
                                content = file_obj.read_text(encoding='utf-8')
                            except UnicodeDecodeError:
                                # Try with cp1252 fallback
                                content = file_obj.read_text(encoding='cp1252')
                            
                            # Write with UTF-8 BOM
                            file_obj.write_text(content, encoding='utf-8-sig')
                            logger.info(f"Added UTF-8 BOM to: {file_obj.name}")
                        except Exception as e:
                            logger.warning(f"Failed to add BOM to {file_obj.name}: {e}")
        else:
            print(f"\n\033[93m[OUTCOMES] Agent-Created Outcomes: None detected\033[0m")
        
        logger.info(f"OLAF Strands Agent execution completed - {len(output_files)} infrastructure files, {len(demo_files)} outcome files")
        
    except Exception as e:
        # Mark execution as failed
        if tracker:
            tracker.mark_failed(str(e))
        
        print(f"Error during execution: {e}")
        if 'logger' in locals():
            logger.error(f"Execution failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INTERRUPTED] Execution stopped by user")
        # Note: tracker.mark_failed() already called in main()'s except block
        sys.exit(130)  # Standard exit code for Ctrl+C
    except Exception as e:
        print(f"\n\n[FATAL ERROR] Unexpected crash: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
