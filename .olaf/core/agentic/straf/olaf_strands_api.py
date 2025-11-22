#!/usr/bin/env python3
"""
OLAF Strands API - Direct Agent Interface (Refactored)
Direct Python API that calls the agent without CLI subprocess overhead
"""

import json
import logging
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

# Import the agent directly
from olaf_strands_agent import OLAFStrandsAgent


class OLAFStrandsAPIDirect:
    """Direct programmatic interface for OLAF Strands agents"""
    
    def __init__(self, project_root: str = ".", aws_profile: str = "bedrock"):
        self.project_root = Path(project_root).resolve()
        self.aws_profile = aws_profile
        
        # Find project root with .olaf
        if not (self.project_root / ".olaf").exists():
            self._find_project_root()
        
        # Storage for background processes
        self.background_tasks = {}
        self.executor = ThreadPoolExecutor(max_workers=5)
        
        # Setup logging
        self.logger = self._setup_logging()
    
    def _find_project_root(self):
        """Find the project root containing .olaf"""
        current_dir = Path(__file__).parent
        test_paths = [
            current_dir / "../../..",  # From .olaf/core/agentic/straf to project root
            current_dir.parent.parent.parent,  # Same but resolved
            self.project_root,
        ]
        
        # Add parent directories
        for parent in self.project_root.parents:
            test_paths.extend([parent, parent / "olaf"])
        
        for test_path in test_paths:
            test_path = test_path.resolve()
            if (test_path / ".olaf").exists():
                self.project_root = test_path
                return
                
        raise FileNotFoundError(f"Could not find .olaf directory from {self.project_root}")
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for the API"""
        logger = logging.getLogger(f"olaf_strands_api_direct")
        logger.setLevel(logging.INFO)
        
        # Don't add handlers if they already exist
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def execute_sync(self, 
                    prompt: str,
                    service_provider: str = "aws-bedrock",
                    model_name: Optional[str] = None,
                    context: str = "",
                    timestamp: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute an agent synchronously (wait for completion)
        
        Args:
            prompt: Prompt file path (relative to .olaf/core/agentic/straf/prompts/) or direct text
            service_provider: AI service provider ('aws-bedrock' or 'openai')
            model_name: Model name (uses default if not specified)
            context: Additional context data
            timestamp: Custom timestamp (YYYYMMDD-HHMMSS-mmm format)
        
        Returns:
            Dict with execution results
        """
        start_time = time.time()
        
        # Generate timestamp if not provided
        if not timestamp:
            # Example: 20251109-103512-123 (YYYYMMDD-HHMMSS-mmm)
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")[:-3]
        
        try:
            # Create agent instance
            agent = OLAFStrandsAgent(
                project_root=self.project_root,
                service_provider=service_provider,
                model_name=model_name,
                aws_profile=self.aws_profile,
                logger=self.logger
            )
            
            # Set timestamp for output files
            agent.timestamp = timestamp
            
            self.logger.info(f"Executing prompt synchronously: {prompt[:50] if len(prompt) > 50 else prompt}")
            
            # Execute the prompt
            result = agent.execute_prompt(
                prompt_input=prompt,
                context=context
            )
            
            execution_time = time.time() - start_time
            
            return {
                'status': 'completed',
                'execution_time': execution_time,
                'timestamp': timestamp,
                'result': result,
                'service_provider': service_provider,
                'model_name': model_name or 'default'
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = str(e)
            
            self.logger.error(f"Synchronous execution failed: {error_msg}")
            
            return {
                'status': 'error',
                'execution_time': execution_time,
                'timestamp': timestamp,
                'error': error_msg,
                'service_provider': service_provider,
                'model_name': model_name or 'default'
            }
    
    def spawn_agent(self, 
                   prompt: str,
                   service_provider: str = "aws-bedrock",
                   model_name: Optional[str] = None,
                   context: str = "",
                   task_id: Optional[str] = None,
                   timestamp: Optional[str] = None) -> Dict[str, Any]:
        """
        Spawn an agent as a background task
        
        Args:
            prompt: Prompt file path (relative to .olaf/core/agentic/straf/prompts/) or direct text
            service_provider: AI service provider ('aws-bedrock' or 'openai')
            model_name: Model name (uses default if not specified)
            context: Additional context data
            task_id: Custom task ID (auto-generated if not provided)
            timestamp: Custom timestamp (YYYYMMDD-HHMMSS-mmm format)
        
        Returns:
            Dict with task_id, status, and process information
        """
        # Generate timestamp if not provided
        if not timestamp:
            # Example: 20251109-103512-123 (YYYYMMDD-HHMMSS-mmm)
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")[:-3]
        
        # Generate task ID if not provided
        if not task_id:
            if len(prompt) > 50:  # Direct text prompt
                prompt_name = "direct-text"
            else:
                prompt_name = Path(prompt).stem
            task_id = f"{timestamp}-{prompt_name}"
        
        try:
            # Submit task to thread pool
            future = self.executor.submit(
                self._execute_background_task,
                prompt, service_provider, model_name, context, timestamp, task_id
            )
            
            # Store task info
            self.background_tasks[task_id] = {
                'task_id': task_id,
                'status': 'running',
                'started_at': datetime.now().isoformat(),
                'future': future,
                'timestamp': timestamp,
                'prompt': prompt[:100] if len(prompt) > 100 else prompt,
                'service_provider': service_provider,
                'model_name': model_name
            }
            
            self.logger.info(f"Agent spawned as background task: {task_id}")
            
            return {
                'status': 'spawned',
                'task_id': task_id,
                'timestamp': timestamp,
                'message': 'Agent spawned successfully as background task'
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'task_id': task_id,
                'error': f"Failed to spawn agent: {e}"
            }
    
    def _execute_background_task(self, prompt, service_provider, model_name, context, timestamp, task_id):
        """Execute task in background thread"""
        try:
            # Create agent instance
            agent = OLAFStrandsAgent(
                project_root=self.project_root,
                service_provider=service_provider,
                model_name=model_name,
                aws_profile=self.aws_profile,
                logger=self.logger
            )
            
            # Set timestamp for output files
            agent.timestamp = timestamp
            
            # Execute the prompt
            result = agent.execute_prompt(
                prompt_input=prompt,
                context=context
            )
            
            # Update task status
            if task_id in self.background_tasks:
                self.background_tasks[task_id].update({
                    'status': 'completed',
                    'completed_at': datetime.now().isoformat(),
                    'result': result
                })
            
            return result
            
        except Exception as e:
            # Update task status
            if task_id in self.background_tasks:
                self.background_tasks[task_id].update({
                    'status': 'failed',
                    'completed_at': datetime.now().isoformat(),
                    'error': str(e)
                })
            raise
    
    def check_status(self, task_id: str) -> Dict[str, Any]:
        """
        Check status of a background agent process
        
        Args:
            task_id: Task ID to check
        
        Returns:
            Dict with status information
        """
        if task_id not in self.background_tasks:
            return {
                'status': 'not_found',
                'task_id': task_id,
                'error': f'Task {task_id} not found'
            }
        
        task_info = self.background_tasks[task_id].copy()
        future = task_info.pop('future', None)
        
        # Check if future is done
        if future and future.done():
            try:
                if not future.exception():
                    task_info['status'] = 'completed'
                else:
                    task_info['status'] = 'failed'
                    task_info['error'] = str(future.exception())
            except Exception as e:
                task_info['status'] = 'failed'
                task_info['error'] = str(e)
        
        return task_info
    
    def get_output(self, task_id: str) -> Dict[str, Any]:
        """
        Get output from a completed agent process
        
        Args:
            task_id: Task ID to get output for
        
        Returns:
            Dict with output and results
        """
        status = self.check_status(task_id)
        
        if status['status'] == 'not_found':
            return status
        
        if status['status'] == 'running':
            return {
                'status': 'still_running',
                'task_id': task_id,
                'message': 'Task is still running, check status later'
            }
        
        # Look for results files in the expected locations
        try:
            findings_dir = self.project_root / '.olaf' / 'work' / 'staging'
            results_pattern = f"*{status['timestamp']}*"
            
            results_files = list(findings_dir.glob(results_pattern))
            
            output = {
                'task_id': task_id,
                'status': status['status'],
                'results_files': [str(f) for f in results_files],
                'task_info': status
            }
            
            # Read main results if available
            for file in results_files:
                if 'results' in file.name and file.suffix == '.md':
                    with open(file, 'r', encoding='utf-8') as f:
                        output['main_result'] = f.read()
                    break
            
            # Include result from task if available
            if 'result' in status:
                output['execution_result'] = status['result']
            
            return output
            
        except Exception as e:
            return {
                'status': 'error',
                'task_id': task_id,
                'error': f'Failed to retrieve output: {e}'
            }
    
    def list_processes(self) -> List[Dict[str, Any]]:
        """
        List all agent processes
        
        Returns:
            List of process status dictionaries
        """
        processes = []
        
        for task_id in self.background_tasks:
            status = self.check_status(task_id)
            processes.append(status)
        
        return processes
    
    def kill_process(self, task_id: str) -> Dict[str, Any]:
        """
        Kill a running agent process
        
        Args:
            task_id: Task ID to kill
            
        Returns:
            Dict with success/failure information
        """
        if task_id not in self.background_tasks:
            return {
                'success': False,
                'error': f'Task {task_id} not found'
            }
        
        task_info = self.background_tasks[task_id]
        future = task_info.get('future')
        
        if not future:
            return {
                'success': False,
                'error': 'No future object found for task'
            }
        
        try:
            # Cancel the future if possible
            cancelled = future.cancel()
            
            if cancelled:
                task_info.update({
                    'status': 'cancelled',
                    'cancelled_at': datetime.now().isoformat()
                })
                return {
                    'success': True,
                    'message': f'Task {task_id} cancelled successfully'
                }
            else:
                # Future is likely already running or completed
                return {
                    'success': False,
                    'error': f'Task {task_id} could not be cancelled (likely already running or completed)'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to cancel task {task_id}: {e}'
            }
    
    def wait_for_completion(self, task_id: str, 
                          check_interval: int = 5, 
                          max_wait: int = 300) -> Dict[str, Any]:
        """
        Wait for an agent process to complete
        
        Args:
            task_id: Task ID to wait for
            check_interval: Seconds between status checks
            max_wait: Maximum seconds to wait
        
        Returns:
            Final status and output
        """
        if task_id not in self.background_tasks:
            return {
                'status': 'not_found',
                'task_id': task_id,
                'error': f'Task {task_id} not found'
            }
        
        future = self.background_tasks[task_id].get('future')
        if not future:
            return {
                'status': 'error',
                'task_id': task_id,
                'error': 'No future object found for task'
            }
        
        start_time = time.time()
        
        try:
            # Wait for the future to complete
            result = future.result(timeout=max_wait)
            
            # Get final output
            output = self.get_output(task_id)
            
            return {
                'status': 'completed',
                'task_id': task_id,
                'wait_time': time.time() - start_time,
                'output': output
            }
            
        except TimeoutError:
            return {
                'status': 'timeout',
                'task_id': task_id,
                'wait_time': max_wait,
                'last_status': self.check_status(task_id)
            }
        except Exception as e:
            return {
                'status': 'error',
                'task_id': task_id,
                'wait_time': time.time() - start_time,
                'error': str(e)
            }


# Convenience functions for quick usage
def execute_sync(prompt: str, **kwargs) -> Dict[str, Any]:
    """Quick synchronous execution function"""
    api = OLAFStrandsAPIDirect()
    return api.execute_sync(prompt, **kwargs)

def spawn_agent(prompt: str, **kwargs) -> Dict[str, Any]:
    """Quick spawn function"""
    api = OLAFStrandsAPIDirect()
    return api.spawn_agent(prompt, **kwargs)

def check_status(task_id: str) -> Dict[str, Any]:
    """Quick status check function"""
    api = OLAFStrandsAPIDirect()
    return api.check_status(task_id)

def get_output(task_id: str) -> Dict[str, Any]:
    """Quick output retrieval function"""
    api = OLAFStrandsAPIDirect()
    return api.get_output(task_id)

def list_processes() -> List[Dict[str, Any]]:
    """Quick process listing function"""
    api = OLAFStrandsAPIDirect()
    return api.list_processes()


if __name__ == "__main__":
    # Example usage
    print("OLAF Strands API Direct - Example Usage")
    print("=======================================")
    
    # Initialize API
    api = OLAFStrandsAPIDirect()
    
    # Example 1: Synchronous execution
    print("\n1. Synchronous execution...")
    result = api.execute_sync(
        prompt="What is 2 + 2?",
        context="Simple math calculation"
    )
    print(f"Sync result: {result}")
    
    # Example 2: Spawn an agent
    print("\n2. Spawning agent...")
    spawn_result = api.spawn_agent(
        prompt="What is 3 + 3?",
        context="Another math calculation"
    )
    print(f"Spawn result: {spawn_result}")
    
    if spawn_result['status'] == 'spawned':
        task_id = spawn_result['task_id']
        
        # Example 3: Check status
        print(f"\n3. Checking status for {task_id}...")
        status = api.check_status(task_id)
        print(f"Status: {status}")
        
        # Example 4: Wait for completion
        print(f"\n4. Waiting for completion...")
        final_result = api.wait_for_completion(task_id, max_wait=60)
        print(f"Final result: {final_result}")
        
        # Example 5: List all processes
        print("\n5. Listing all processes...")
        processes = api.list_processes()
        for proc in processes:
            print(f"  {proc}")