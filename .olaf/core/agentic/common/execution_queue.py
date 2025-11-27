#!/usr/bin/env python3
"""
STRAF Execution Queue Manager

Manages a queue of pending executions to prevent resource exhaustion.
Limits concurrent executions and automatically starts queued tasks when slots become available.

Features:
- FIFO queue for pending executions
- Configurable max concurrent executions (default: 3)
- Auto-starts queued tasks when slots available
- Persistent queue across restarts
- Status monitoring
"""

import json
import os
import sys
import time
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List
import subprocess

# Import workspace utilities
sys.path.insert(0, str(Path(__file__).parent.parent / "straf-cli"))
try:
    from utils.workspace import find_workspace_root, get_workspace_work_dir
    WORKSPACE_UTIL_AVAILABLE = True
except ImportError:
    WORKSPACE_UTIL_AVAILABLE = False


class ExecutionQueue:
    """
    Manages queue of STRAF executions with concurrency limits.
    
    Usage:
        queue = ExecutionQueue(max_concurrent=3)
        
        # Try to execute (returns True if started, False if queued)
        started = queue.enqueue_execution(
            command=["python", "script.py"],
            description="My task",
            parameters={"key": "value"}
        )
        
        # Check status
        status = queue.get_status()
    """
    
    def __init__(self, max_concurrent: int = 3, project_root: Optional[Path] = None):
        """
        Initialize execution queue.
        
        Args:
            max_concurrent: Maximum number of concurrent executions (default: 3)
            project_root: Project root directory (auto-detected if None)
        """
        if project_root is None:
            if WORKSPACE_UTIL_AVAILABLE:
                project_root = find_workspace_root()
            else:
                project_root = self._find_project_root()
        
        self.project_root = project_root
        self.max_concurrent = max_concurrent
        
        # Setup directories using workspace utility if available
        if WORKSPACE_UTIL_AVAILABLE:
            work_dir = get_workspace_work_dir("staging/straf")
            self.queue_dir = work_dir / "queue"
            self.locks_dir = work_dir / "locks"
        else:
            self.queue_dir = project_root / ".olaf/work/staging/straf/queue"
            self.locks_dir = project_root / ".olaf/work/staging/straf/locks"
        
        self.queue_dir.mkdir(parents=True, exist_ok=True)
        self.locks_dir.mkdir(parents=True, exist_ok=True)
        
        # Queue file
        self.queue_file = self.queue_dir / "pending_queue.json"
        
        # Load or initialize queue
        self._load_queue()
    
    @staticmethod
    def _find_project_root() -> Path:
        """Find project root by looking for .olaf directory."""
        current = Path.cwd()
        
        if (current / ".olaf").exists():
            return current
        
        for parent in current.parents:
            if (parent / ".olaf").exists():
                return parent
        
        return current
    
    def _load_queue(self):
        """Load pending queue from disk."""
        if self.queue_file.exists():
            try:
                with open(self.queue_file, 'r', encoding='utf-8') as f:
                    self.queue = json.load(f)
            except Exception as e:
                print(f"Warning: Could not load queue file: {e}", file=sys.stderr)
                self.queue = []
        else:
            self.queue = []
    
    def _save_queue(self):
        """Save pending queue to disk."""
        try:
            with open(self.queue_file, 'w', encoding='utf-8') as f:
                json.dump(self.queue, f, indent=2)
        except Exception as e:
            print(f"Error: Could not save queue file: {e}", file=sys.stderr)
    
    def _count_running_executions(self) -> int:
        """Count currently running executions by checking lock files."""
        if not self.locks_dir.exists():
            return 0
        
        running_count = 0
        for lock_file in self.locks_dir.glob("execution-*.lock"):
            try:
                # Read lock file to get PID
                lock_data = json.loads(lock_file.read_text(encoding='utf-8'))
                pid = lock_data.get('pid')
                
                # Check if process is actually running
                if pid and self._is_process_running(pid):
                    running_count += 1
                else:
                    # Zombie lock file - clean it up
                    print(f"Cleaning up zombie lock file: {lock_file}")
                    lock_file.unlink()
                    
            except Exception as e:
                print(f"Warning: Could not check lock file {lock_file}: {e}", file=sys.stderr)
        
        return running_count
    
    @staticmethod
    def _is_process_running(pid: int) -> bool:
        """Check if a process is running."""
        try:
            if sys.platform == 'win32':
                # Windows
                result = subprocess.run(
                    ['tasklist', '/FI', f'PID eq {pid}', '/NH'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                return str(pid) in result.stdout
            else:
                # Unix-like
                os.kill(pid, 0)
                return True
        except (subprocess.TimeoutExpired, ProcessLookupError, OSError):
            return False
    
    def enqueue_execution(
        self,
        command: List[str],
        description: str,
        parameters: Optional[Dict[str, Any]] = None,
        priority: int = 0
    ) -> Dict[str, Any]:
        """
        Enqueue an execution. Starts immediately if slots available, queues otherwise.
        Also processes pending queue if slots became available.
        
        Args:
            command: Command to execute as list (e.g., ["python", "script.py", "--arg", "value"])
            description: Human-readable description
            parameters: Optional parameters dictionary
            priority: Priority level (higher = executed first, default: 0)
            
        Returns:
            dict: Status with keys:
                - status: "started" or "queued"
                - position: Queue position if queued (1-based)
                - running_count: Number of currently running executions
                - queue_size: Number of pending executions
        """
        # First, try to process any pending queue items
        self.process_queue()
        
        running_count = self._count_running_executions()
        
        # Check if we have available slots
        if running_count < self.max_concurrent:
            # Start execution immediately
            try:
                process = subprocess.Popen(
                    command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    cwd=self.project_root
                )
                
                print(f"✅ Started execution (PID {process.pid}): {description}")
                
                # Wait for spawned process to create its lock file
                # Python processes need time to start and run their initialization code
                time.sleep(1.0)
                
                return {
                    "status": "started",
                    "pid": process.pid,
                    "description": description,
                    "running_count": running_count + 1,
                    "queue_size": len(self.queue)
                }
            except Exception as e:
                print(f"❌ Failed to start execution: {e}", file=sys.stderr)
                # Fall through to queue it
        
        # No slots available - add to queue
        queue_entry = {
            "command": command,
            "description": description,
            "parameters": parameters or {},
            "priority": priority,
            "enqueued_at": datetime.now().isoformat(),
            "attempts": 0
        }
        
        self.queue.append(queue_entry)
        
        # Sort by priority (higher first), then by enqueue time (FIFO)
        self.queue.sort(key=lambda x: (-x['priority'], x['enqueued_at']))
        
        self._save_queue()
        
        position = next(i for i, item in enumerate(self.queue, 1) if item == queue_entry)
        
        print(f"⏸️  Queued execution (position {position}/{len(self.queue)}): {description}")
        print(f"   Running: {running_count}/{self.max_concurrent}")
        
        return {
            "status": "queued",
            "position": position,
            "description": description,
            "running_count": running_count,
            "queue_size": len(self.queue)
        }
    
    def process_queue(self) -> int:
        """
        Process pending queue - start executions if slots available.
        
        Returns:
            Number of executions started
        """
        started_count = 0
        
        while self.queue:
            running_count = self._count_running_executions()
            
            # No available slots
            if running_count >= self.max_concurrent:
                break
            
            # Get next item from queue (FIFO with priority)
            queue_entry = self.queue.pop(0)
            self._save_queue()
            
            # Try to start execution
            try:
                process = subprocess.Popen(
                    queue_entry['command'],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    cwd=self.project_root
                )
                
                print(f"✅ Dequeued and started (PID {process.pid}): {queue_entry['description']}")
                started_count += 1
                
            except Exception as e:
                print(f"❌ Failed to start queued execution: {e}", file=sys.stderr)
                
                # Retry logic - put back in queue if not too many attempts
                queue_entry['attempts'] += 1
                if queue_entry['attempts'] < 3:
                    print(f"   Requeuing (attempt {queue_entry['attempts']}/3)")
                    self.queue.append(queue_entry)
                    self._save_queue()
                else:
                    print(f"   Max attempts reached - discarding")
        
        return started_count
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current queue status.
        
        Returns:
            dict: Status information
        """
        running_count = self._count_running_executions()
        
        return {
            "running_count": running_count,
            "max_concurrent": self.max_concurrent,
            "available_slots": max(0, self.max_concurrent - running_count),
            "queue_size": len(self.queue),
            "queued_executions": [
                {
                    "position": i + 1,
                    "description": item['description'],
                    "priority": item['priority'],
                    "enqueued_at": item['enqueued_at'],
                    "attempts": item['attempts']
                }
                for i, item in enumerate(self.queue)
            ]
        }
    
    def clear_queue(self):
        """Clear all pending executions from queue."""
        self.queue = []
        self._save_queue()
        print("✅ Queue cleared")
    
    def print_status(self):
        """Print current status in user-friendly format."""
        status = self.get_status()
        
        print(f"\n{'='*80}")
        print(f"STRAF EXECUTION QUEUE STATUS")
        print(f"{'='*80}\n")
        
        print(f"Running: {status['running_count']}/{status['max_concurrent']}")
        print(f"Available slots: {status['available_slots']}")
        print(f"Queued: {status['queue_size']}")
        
        if status['queued_executions']:
            print(f"\n{'='*80}")
            print(f"PENDING QUEUE (FIFO)")
            print(f"{'='*80}\n")
            
            for item in status['queued_executions']:
                priority_str = f" [Priority: {item['priority']}]" if item['priority'] != 0 else ""
                print(f"#{item['position']}{priority_str} {item['description']}")
                print(f"   Enqueued: {item['enqueued_at']}")
                if item['attempts'] > 0:
                    print(f"   Attempts: {item['attempts']}/3")
                print()


def main():
    """Command-line interface for queue management."""
    import argparse
    
    parser = argparse.ArgumentParser(description="STRAF Execution Queue Manager")
    parser.add_argument('--max-concurrent', type=int, default=3, help='Maximum concurrent executions')
    parser.add_argument('--status', action='store_true', help='Show queue status')
    parser.add_argument('--process', action='store_true', help='Process queue (start pending executions)')
    parser.add_argument('--clear', action='store_true', help='Clear pending queue')
    parser.add_argument('--watch', action='store_true', help='Watch mode - auto-process queue every 10s')
    
    args = parser.parse_args()
    
    queue = ExecutionQueue(max_concurrent=args.max_concurrent)
    
    if args.clear:
        queue.clear_queue()
    elif args.process:
        started = queue.process_queue()
        print(f"\n✅ Started {started} execution(s) from queue")
        queue.print_status()
    elif args.watch:
        print(f"Watching queue (processing every 10 seconds)...")
        print("Press Ctrl+C to stop\n")
        
        try:
            while True:
                started = queue.process_queue()
                if started > 0:
                    print(f"\n{'='*80}")
                    print(f"Started {started} execution(s) from queue at {datetime.now()}")
                    print(f"{'='*80}\n")
                
                queue.print_status()
                time.sleep(10)
                
        except KeyboardInterrupt:
            print("\n\nStopped watching")
    else:
        # Default: show status
        queue.print_status()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
