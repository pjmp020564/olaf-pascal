"""LLM Refactor Agent - AWS Strands SDK implementation with tools."""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging
import time

# CRITICAL: Bypass all tool confirmations for autonomous execution
os.environ['BYPASS_TOOL_CONSENT'] = 'true'

# Import AWS Strands SDK
try:
    from strands import Agent
    from strands_tools import file_read, editor, workflow
    STRANDS_AVAILABLE = True
except ImportError:
    STRANDS_AVAILABLE = False
    print("ERROR: AWS Strands SDK not available")

logger = logging.getLogger(__name__)


class LLMRefactorAgent:
    """
    Agent that executes complex refactorings using AWS Strands SDK with tools.
    
    Tools available:
    - file_read: Read file contents
    - editor: Edit existing files (NO file_write - orchestrator handles that)
    - workflow: Multi-step planning
    """
    
    def __init__(self, bedrock_runtime, model_id: str, prompt_path: Path, workspace_root: Path, aws_profile: str = 'bedrock', aws_region: str = 'us-east-1'):
        if not STRANDS_AVAILABLE:
            raise ImportError("AWS Strands SDK is required for LLMRefactorAgent")
        
        self.bedrock_runtime = bedrock_runtime  # Keep for compatibility
        self.model_id = model_id
        self.workspace_root = Path(workspace_root)
        self.system_prompt = self._load_system_prompt(prompt_path)
        self.aws_profile = aws_profile
        self.aws_region = aws_region
        
        # CRITICAL: Create a fresh boto3 session with the profile
        # Then set credentials in environment so BedrockModel picks them up
        import boto3
        from strands.models import BedrockModel
        
        session = boto3.Session(profile_name=aws_profile, region_name=aws_region)
        credentials = session.get_credentials()
        
        # Set environment variables BEFORE creating BedrockModel
        if credentials:
            os.environ['AWS_ACCESS_KEY_ID'] = credentials.access_key
            os.environ['AWS_SECRET_ACCESS_KEY'] = credentials.secret_key
            if credentials.token:
                os.environ['AWS_SESSION_TOKEN'] = credentials.token
        os.environ['AWS_DEFAULT_REGION'] = aws_region
        os.environ['AWS_REGION'] = aws_region  # Some SDKs use this instead
        
        logger.info(f"  ✓ AWS credentials set from profile '{aws_profile}' in region '{aws_region}'")
        logger.info(f"  ✓ Access Key: {credentials.access_key[:10]}... (valid)")
        
        # Create BedrockModel - it will use environment variables
        bedrock_model = BedrockModel(
            model_id=model_id,
            temperature=0.1,  # Low temperature for consistent refactoring
            max_tokens=16000,
            streaming=True  # Enable streaming for better observability
        )
        
        # Create AWS Strands agent with file manipulation tools
        logger.info("")
        logger.info("🔧 Creating AWS Strands SDK Agent...")
        logger.info(f"   Model: {model_id}")
        logger.info(f"   Tools: file_read, editor, file_write, workflow")
        logger.info(f"   Streaming: Enabled for real-time progress")
        
        from strands_tools import file_write
        
        # Note: Strands SDK will automatically log tool calls when streaming is enabled
        self.agent = Agent(
            model=bedrock_model,
            tools=[file_read, editor, file_write, workflow]
        )
        
        logger.info("")
        logger.info("="*80)
        logger.info("✅ AWS STRANDS SDK LLM REFACTOR AGENT INITIALIZED")
        logger.info("="*80)
        logger.info(f"✓ Model: {model_id}")
        logger.info(f"✓ Tools enabled:")
        logger.info(f"   • file_read   - Read files incrementally")
        logger.info(f"   • editor      - Edit existing files surgically") 
        logger.info(f"   • file_write  - ONLY for new .js/.py class files (extract_class)")
        logger.info(f"   • workflow    - Final summary only (NO file_write for this!)")
        logger.info(f"✓ Workspace: {workspace_root}")
        logger.info(f"✓ AWS Profile: {aws_profile}")
        logger.info(f"✓ AWS Region: {aws_region}")
        logger.info(f"✓ BYPASS_TOOL_CONSENT: {os.getenv('BYPASS_TOOL_CONSENT', 'false')}")
        logger.info(f"✓ Can create new files for split_class refactoring")
        logger.info("="*80)
        logger.info("")
    
    def _load_system_prompt(self, prompt_path: Path) -> str:
        """Load the system prompt from file."""
        try:
            return prompt_path.read_text(encoding='utf-8')
        except Exception as e:
            logger.warning(f"Could not load system prompt: {e}, using default")
            return self._get_default_prompt()
    
    def _get_default_prompt(self) -> str:
        """Default system prompt for AWS Strands refactoring agent."""
        return """You are an expert code refactoring assistant using AWS Strands SDK tools.

## Your Tools

- **file_read**: Read any file - use this FIRST to understand code
- **file_write**: Create new files (for extract_class refactorings)
- **editor**: Edit existing files with surgical precision
- **think**: Reason through complex refactorings step-by-step
- **workflow**: Break large refactorings into steps

## Refactoring Approach

1. **READ FIRST**: Always use file_read to see the current code
2. **THINK**: Use think tool to plan your refactoring strategy
3. **EDIT SURGICALLY**: Use editor to make precise changes (NOT full rewrites)
4. **CREATE IF NEEDED**: Use file_write only for NEW files (extract_class)
5. **VERIFY**: Ensure changes preserve behavior

## Refactoring Types

- **extract_method**: Extract blocks → well-named methods
- **extract_class**: Split classes → use file_write for new files
- **reduce_complexity**: Simplify conditionals, reduce nesting
- **introduce_strategy_pattern**: Replace if/else with strategies
- **separate_concerns**: Split mixed responsibilities

## Critical Rules

✓ ALWAYS use tools (never output code in chat)
✓ Use editor for surgical edits (not full file replacement)
✓ Use file_write ONLY for NEW files
✓ Preserve functionality - NO behavior changes
✓ Work incrementally

Start by reading the target file!"""
    
    async def refactor_file(
        self,
        file_path: str,
        file_content: str,
        violations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Apply refactorings using AWS Strands agent with tools.
        
        Args:
            file_path: Relative path from workspace root
            file_content: Current content (for logging, agent will re-read)
            violations: List of violations to fix
        
        Returns:
            Result with success status and summary
        """
        if not violations:
            return {"success": False, "error": "No violations to fix"}
        
        # Build task description
        violations_text = self._format_violations(violations)
        
        # Construct absolute path for agent
        abs_file_path = str(self.workspace_root / file_path)
        
        user_message = f"""{self.system_prompt}

TARGET FILE: {abs_file_path}

REFACTORINGS TO APPLY ({len(violations)}):
{violations_text}

EXECUTION STEPS:
1. Use file_read to read the file
2. Use think to plan your approach
3. Use editor to apply changes
4. If extract_class: use file_write for new files
5. Summarize what you did

BEGIN REFACTORING NOW!"""
        
        logger.info("="*80)
        logger.info("AWS STRANDS REFACTORING REQUEST")
        logger.info("="*80)
        logger.info(f"Model: {self.model_id}")
        logger.info(f"File: {file_path}")
        logger.info(f"Absolute: {abs_file_path}")
        logger.info(f"Violations: {len(violations)}")
        for i, v in enumerate(violations, 1):
            action = v.get('recommendation', {}).get('action', '?')
            logger.info(f"  {i}. {action}")
        logger.info("="*80)
        
        try:
            start_time = time.time()
            
            logger.info("="*80)
            logger.info("🤖 AWS STRANDS SDK AGENT STARTING")
            logger.info("="*80)
            logger.info(f"✓ Agent initialized with AWS Strands SDK")
            logger.info(f"✓ Available tools: file_read, file_write, editor, think, workflow")
            logger.info(f"✓ BYPASS_TOOL_CONSENT: {os.getenv('BYPASS_TOOL_CONSENT', 'false')}")
            logger.info(f"✓ Model: {self.model_id}")
            logger.info("="*80)
            logger.info("")
            logger.info("📝 USER PROMPT SENT TO AGENT:")
            logger.info("-" * 80)
            logger.info(user_message)
            logger.info("-" * 80)
            logger.info("")
            
            # Run AWS Strands agent (it will use tools automatically)
            logger.info("▶ Executing AWS Strands Agent.run()...")
            logger.info("  (Agent will autonomously call tools: file_read, editor, file_write, workflow)")
            logger.info("")
            
            response = self.agent(user_message)  # Call agent like a function
            
            elapsed = time.time() - start_time
            
            logger.info("")
            logger.info("="*80)
            logger.info("✅ AWS STRANDS SDK AGENT COMPLETE")
            logger.info("="*80)
            logger.info(f"⏱️  Elapsed time: {elapsed:.2f}s")
            logger.info(f"📊 Status: SUCCESS")
            logger.info("")
            logger.info("📤 AGENT RESPONSE:")
            logger.info("-" * 80)
            logger.info(response)
            logger.info("-" * 80)
            logger.info("="*80)
            
            # Convert AgentResult to string if needed
            response_text = str(response) if hasattr(response, '__str__') else response
            
            return {
                "success": True,
                "summary": response_text,
                "elapsed_time": elapsed,
                "violations_applied": len(violations),
                "file_path": file_path
            }
            
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error("")
            logger.error("="*80)
            logger.error("❌ AWS STRANDS SDK AGENT FAILED")
            logger.error("="*80)
            logger.error(f"⏱️  Elapsed: {elapsed:.2f}s before error")
            logger.error(f"❌ Error: {str(e)}")
            logger.error("")
            logger.error("📋 Full Traceback:")
            logger.error("-" * 80)
            import traceback
            logger.error(traceback.format_exc())
            logger.error("-" * 80)
            logger.error("="*80)
            return {
                "success": False,
                "error": f"Refactoring failed: {str(e)}"
            }
    
    def _format_violations(self, violations: List[Dict[str, Any]]) -> str:
        """Format violations as clear instructions."""
        lines = []
        for i, v in enumerate(violations, 1):
            action = v.get('action', 'unknown')
            location = v.get('violation', {}).get('location', 'unknown')
            rationale = v.get('violation', {}).get('rationale', 'no description')
            steps = v.get('steps', [])
            
            lines.append(f"{i}. [{action}] @ {location}")
            lines.append(f"   Issue: {rationale}")
            if steps:
                lines.append(f"   Steps to apply:")
                for step in steps:
                    lines.append(f"      - {step}")
            lines.append("")
        
        return "\n".join(lines)
    
    async def apply_refactoring(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        With AWS Strands SDK, files are ALREADY modified by tools!
        This method just returns confirmation.
        
        Args:
            result: Result from refactor_file()
        
        Returns:
            Status confirming tools executed
        """
        if not result.get('success'):
            return result
        
        # Agent already used file_write/editor tools to modify files
        logger.info("✓ Files already modified by AWS Strands tools")
        
        # Parse agent's summary to extract file counts and paths
        # The workflow tool output might contain JSON with counts
        summary = result.get('summary', '')
        files_created = 0
        files_modified = 1  # At least the target file
        created_files_list = []
        
        # Try to parse JSON from workflow output
        import json
        import re
        
        # Look for JSON patterns in the summary
        json_match = re.search(r'\{[^}]*"files_created"[^}]*\}', summary, re.DOTALL)
        if json_match:
            try:
                parsed = json.loads(json_match.group())
                
                # Handle both formats: array of strings or integer count
                if isinstance(parsed.get('files_created'), list):
                    created_files_list = parsed.get('files_created', [])
                    files_created = len(created_files_list)
                else:
                    files_created = parsed.get('files_created', 0)
                
                # Handle files_modified
                if isinstance(parsed.get('files_modified'), list):
                    files_modified = len(parsed.get('files_modified', []))
                else:
                    files_modified = parsed.get('files_modified', files_modified)
            except json.JSONDecodeError:
                pass
        
        # Fallback: Count "Tool #X: file_write" in logs
        # (Not ideal but gives accurate count)
        if files_created == 0:
            file_write_count = summary.count('file_write')
            if file_write_count > 0:
                files_created = file_write_count
        
        return {
            "success": True,
            "files_modified": files_modified,
            "files_created": files_created,
            "created_files": created_files_list,  # List of relative paths
            "summary": summary
        }
