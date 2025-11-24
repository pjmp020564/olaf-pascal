"""
STRAF Spawn Tool - Allows a STRAF agent to spawn child STRAF agents
This enables autonomous multi-agent orchestration for complex tasks
"""

import subprocess
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional

def create_straf_spawn_tool(project_root: Path, logger: logging.Logger):
    """
    Create a tool that allows spawning child STRAF agents
    
    This enables autonomous orchestration where:
    1. Master agent reads execution plan
    2. For each task, spawns agents to:
       - Generate task prompt
       - Execute generated prompt
    3. Master monitors completion and proceeds
    """
    
    def spawn_straf_agent(
        prompt: str,
        context: str = "",
        tool_mode: str = "standard",
        aws_profile: str = "bedrock",
        timeout: int = 1800,
        description: str = ""
    ) -> Dict[str, Any]:
        """
        Spawn a child STRAF agent to execute a prompt autonomously
        
        Args:
            prompt: Path to prompt file or direct prompt text
            context: Context variables as key=value pairs (comma-separated)
            tool_mode: Tool mode for child agent (minimal, standard, full)
            aws_profile: AWS profile to use for authentication
            timeout: Maximum execution time in seconds (default 1800 = 30 min)
            description: Human-readable description of what this agent will do
            
        Returns:
            Dictionary with:
            - success: bool
            - stdout: str (agent output)
            - stderr: str (error output)
            - exit_code: int
            - results_file: str (path to results file)
            - execution_time: float (seconds)
            
        Example:
            # Spawn agent to generate a prompt
            result = spawn_straf_agent(
                prompt="tasks/generate-task-prompt.md",
                context="task_id=1.1,task_name=collect-metadata",
                description="Generate prompt for task 1.1: Collect repository metadata"
            )
            
            # Check if successful
            if result['success']:
                print(f"Agent completed in {result['execution_time']}s")
                print(f"Results: {result['results_file']}")
            else:
                print(f"Agent failed: {result['stderr']}")
        """
        
        logger.info(f"[SPAWN] Spawning child STRAF agent")
        logger.info(f"[SPAWN]   Description: {description}")
        logger.info(f"[SPAWN]   Prompt: {prompt}")
        logger.info(f"[SPAWN]   Context: {context}")
        logger.info(f"[SPAWN]   Tool mode: {tool_mode}")
        logger.info(f"[SPAWN]   Timeout: {timeout}s")
        
        # Build command
        straf_script = project_root / ".olaf" / "core" / "agentic" / "straf" / "olaf_strands_agent.py"
        
        cmd = [
            "python",
            str(straf_script),
            "--prompt", prompt,
            "--tool-mode", tool_mode,
            "--aws-profile", aws_profile,
            "--timeout", str(timeout)
        ]
        
        if context:
            cmd.extend(["--context", context])
        
        logger.info(f"[SPAWN] Command: {' '.join(cmd)}")
        
        # Execute child agent with real-time output streaming
        try:
            import time
            import signal
            start_time = time.time()
            
            # Start process with pipes for real-time output
            process = subprocess.Popen(
                cmd,
                cwd=str(project_root),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding='utf-8',
                errors='replace',
                bufsize=1,  # Line buffered
                universal_newlines=True
            )
            
            # Stream output in real-time
            stdout_lines = []
            stderr_lines = []
            results_file = None
            
            import sys
            
            try:
                # Poll for output
                while True:
                    # Check if process has finished
                    retcode = process.poll()
                    
                    # Read available output
                    try:
                        stdout_line = process.stdout.readline()
                        if stdout_line:
                            print(stdout_line, end='', flush=True)  # Stream to parent
                            stdout_lines.append(stdout_line)
                            # Look for results file
                            if 'Results:' in stdout_line and '.md' in stdout_line:
                                parts = stdout_line.split('Results:')
                                if len(parts) > 1:
                                    results_file = parts[1].strip()
                    except:
                        pass
                    
                    try:
                        stderr_line = process.stderr.readline()
                        if stderr_line:
                            print(stderr_line, end='', flush=True, file=sys.stderr)
                            stderr_lines.append(stderr_line)
                    except:
                        pass
                    
                    # Break if process finished and no more output
                    if retcode is not None and not stdout_line and not stderr_line:
                        break
                    
                    # Check timeout
                    if (time.time() - start_time) > timeout:
                        process.terminate()
                        time.sleep(1)
                        if process.poll() is None:
                            process.kill()
                        raise subprocess.TimeoutExpired(cmd, timeout)
                        
            except KeyboardInterrupt:
                # Handle Ctrl+C - terminate child gracefully
                logger.info(f"[SPAWN] Interrupted - terminating child agent...")
                process.terminate()
                time.sleep(1)
                if process.poll() is None:
                    process.kill()
                raise
            
            execution_time = time.time() - start_time
            
            # Truncate output to prevent context overflow
            # Only keep last 50 lines of stdout/stderr for summary
            MAX_OUTPUT_LINES = 50
            stdout_text = ''.join(stdout_lines)
            stderr_text = ''.join(stderr_lines)
            
            if len(stdout_lines) > MAX_OUTPUT_LINES:
                truncated_stdout = ''.join(stdout_lines[-MAX_OUTPUT_LINES:])
                stdout_summary = f"[OUTPUT TRUNCATED - showing last {MAX_OUTPUT_LINES} lines of {len(stdout_lines)} total]\n{truncated_stdout}"
            else:
                stdout_summary = stdout_text
                
            if len(stderr_lines) > MAX_OUTPUT_LINES:
                truncated_stderr = ''.join(stderr_lines[-MAX_OUTPUT_LINES:])
                stderr_summary = f"[OUTPUT TRUNCATED - showing last {MAX_OUTPUT_LINES} lines of {len(stderr_lines)} total]\n{truncated_stderr}"
            else:
                stderr_summary = stderr_text
            
            response = {
                'success': retcode == 0,
                'stdout': stdout_summary,  # Truncated for context efficiency
                'stderr': stderr_summary,  # Truncated for context efficiency
                'exit_code': retcode,
                'results_file': results_file,
                'execution_time': execution_time,
                'description': description
            }
            
            logger.info(f"[SPAWN] Child agent completed in {execution_time:.1f}s (exit code: {retcode})")
            if results_file:
                logger.info(f"[SPAWN] Results file: {results_file}")
            
            return response
            
        except subprocess.TimeoutExpired as e:
            logger.error(f"[SPAWN] Child agent timed out after {timeout}s")
            return {
                'success': False,
                'stdout': e.stdout or "",
                'stderr': f"TIMEOUT: Agent execution exceeded {timeout}s",
                'exit_code': -1,
                'results_file': None,
                'execution_time': timeout,
                'description': description
            }
        except Exception as e:
            logger.error(f"[SPAWN] Failed to spawn child agent: {e}")
            return {
                'success': False,
                'stdout': "",
                'stderr': str(e),
                'exit_code': -1,
                'results_file': None,
                'execution_time': 0,
                'description': description
            }
    
    # Register as Strands tool
    from strands import tool
    
    @tool
    def spawn_straf_child_agent(
        prompt: str,
        context: str = "",
        tool_mode: str = "standard",
        aws_profile: str = "bedrock",
        timeout: int = 1800,
        description: str = ""
    ) -> str:
        """
        Spawn a child STRAF agent to autonomously execute a task.
        
        Use this tool to delegate work to specialized agents, enabling:
        - Multi-agent orchestration for complex workflows
        - Parallel task execution
        - Specialized agent roles (prompt generation, execution, validation)
        
        The child agent runs independently with its own tools and context,
        then returns results that can be used by the parent agent.
        
        Args:
            prompt: Path to prompt file (e.g., "tasks/generate-prompt.md") or direct prompt text
            context: Context variables as "key=value,key2=value2" format
            tool_mode: Tool capabilities for child - "minimal", "standard", or "full"
            aws_profile: AWS Bedrock profile name (default "bedrock")
            timeout: Maximum execution time in seconds (default 1800 = 30 min)
            description: What this child agent will do (for logging/tracking)
            
        Returns:
            JSON string with execution results including success status, output, and results file path
            
        Example usage:
            # Generate a prompt using child agent
            result = spawn_straf_child_agent(
                prompt="tasks/setup/create-layer1-prompt.md",
                context="layer=1,task_count=3",
                description="Generate Layer 1 data collection prompt"
            )
            
            # Execute the generated prompt with another child agent
            result2 = spawn_straf_child_agent(
                prompt=".olaf/core/skills/onboard-me/tasks/layer-1/collect-data.md",
                context="repo_path=.",
                tool_mode="full",
                description="Execute Layer 1 data collection"
            )
        """
        result = spawn_straf_agent(
            prompt=prompt,
            context=context,
            tool_mode=tool_mode,
            aws_profile=aws_profile,
            timeout=timeout,
            description=description
        )
        
        # Return MINIMAL info to prevent context overflow
        # Full output was already streamed in real-time
        minimal_result = {
            'success': result['success'],
            'exit_code': result['exit_code'],
            'execution_time': result['execution_time'],
            'results_file': result['results_file'],
            'description': result['description']
        }
        
        # Only include last 5 lines of output for quick reference
        if result['stdout']:
            lines = result['stdout'].split('\n')
            minimal_result['output_preview'] = '\n'.join(lines[-5:]) if len(lines) > 5 else result['stdout']
        
        if result['stderr'] and not result['success']:
            lines = result['stderr'].split('\n')
            minimal_result['error_preview'] = '\n'.join(lines[-5:]) if len(lines) > 5 else result['stderr']
        
        # Return as compact JSON to minimize token usage
        return json.dumps(minimal_result)
    
    return spawn_straf_child_agent
