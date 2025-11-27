#!/usr/bin/env python3
"""
STRAF Execution Watcher Service

Monitors lock files for running STRAF/Strands executions and provides
real-time notifications when executions complete or fail.

Features:
- Monitors .olaf/work/staging/straf/locks/ directory
- Shows running executions with PID, start time, skill/command
- Notifies when executions complete or fail
- Watch mode for continuous monitoring
- Desktop notifications (optional)

Usage:
    # List currently running executions
    python watch_executions.py
    
    # Watch mode - continuous monitoring
    python watch_executions.py --watch
    
    # Watch with desktop notifications
    python watch_executions.py --watch --notify
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import subprocess


class ExecutionWatcher:
    """Monitor STRAF execution lock files for status changes"""
    
    def __init__(self, project_root: Optional[Path] = None):
        """
        Initialize execution watcher.
        
        Args:
            project_root: Project root directory (auto-detected if None)
        """
        if project_root is None:
            project_root = self._find_project_root()
        
        self.project_root = project_root
        self.locks_dir = project_root / ".olaf/work/staging/straf/locks"
        self.tracking_dir = project_root / ".olaf/work/staging/straf/tracking"
        self.known_executions = {}  # Track known executions
    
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
    
    def get_running_executions(self) -> List[Dict]:
        """
        Get list of currently running executions from lock files.
        
        Returns:
            List of execution info dictionaries
        """
        if not self.locks_dir.exists():
            return []
        
        running = []
        for lock_file in self.locks_dir.glob("execution-*.lock"):
            try:
                lock_data = json.loads(lock_file.read_text(encoding='utf-8'))
                
                # Check if process is actually running
                pid = lock_data.get('pid')
                if pid and self._is_process_running(pid):
                    lock_data['lock_file'] = str(lock_file)
                    running.append(lock_data)
                else:
                    # Process died without cleanup - mark as zombie
                    lock_data['status'] = 'zombie'
                    lock_data['lock_file'] = str(lock_file)
                    running.append(lock_data)
                    
            except Exception as e:
                print(f"Warning: Could not read {lock_file}: {e}", file=sys.stderr)
        
        return running
    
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
    
    def get_completed_executions(self, since: Optional[datetime] = None) -> List[Dict]:
        """
        Get list of completed executions from tracking files.
        
        Args:
            since: Only return executions completed after this time
            
        Returns:
            List of completed execution info dictionaries
        """
        if not self.tracking_dir.exists():
            return []
        
        completed = []
        for tracking_file in self.tracking_dir.glob("execution-*.json"):
            try:
                tracking_data = json.loads(tracking_file.read_text(encoding='utf-8'))
                
                # Only include completed/failed executions
                if tracking_data.get('status') in ['complete', 'failed']:
                    # Filter by time if specified
                    if since:
                        completed_at = tracking_data.get('completed_at')
                        if completed_at:
                            completion_time = datetime.fromisoformat(completed_at)
                            if completion_time <= since:
                                continue
                    
                    tracking_data['tracking_file'] = str(tracking_file)
                    completed.append(tracking_data)
                    
            except Exception as e:
                print(f"Warning: Could not read {tracking_file}: {e}", file=sys.stderr)
        
        # Sort by completion time (most recent first)
        completed.sort(
            key=lambda x: x.get('completed_at', ''),
            reverse=True
        )
        
        return completed
    
    def print_status(self):
        """Print current status of all executions."""
        running = self.get_running_executions()
        
        if not running:
            print("No running executions")
            return
        
        print(f"\n{'='*80}")
        print(f"RUNNING STRAF EXECUTIONS ({len(running)})")
        print(f"{'='*80}\n")
        
        for exec_info in running:
            status = exec_info.get('status', 'unknown')
            pid = exec_info.get('pid', 'N/A')
            skill = exec_info.get('skill_or_command', 'unknown')
            exec_type = exec_info.get('execution_type', 'unknown')
            started = exec_info.get('started_at', 'unknown')
            description = exec_info.get('description', '')
            
            # Calculate elapsed time
            try:
                start_time = datetime.fromisoformat(started)
                elapsed = datetime.now() - start_time
                elapsed_str = f"{elapsed.total_seconds():.0f}s"
            except:
                elapsed_str = "unknown"
            
            # Status indicator
            if status == 'zombie':
                status_icon = "💀"
                status_color = "\033[91m"  # Red
            else:
                status_icon = "🔄"
                status_color = "\033[92m"  # Green
            
            print(f"{status_icon} {status_color}[{exec_type.upper()}]\033[0m {skill}")
            
            # Show description if available
            if description:
                print(f"   📝 {description}")
            
            print(f"   PID: {pid} | Started: {started} | Elapsed: {elapsed_str}")
            
            if status == 'zombie':
                print(f"   \033[93mWarning: Process died without cleanup\033[0m")
            
            print()
    
    def watch(self, interval: int = 5, notify: bool = False):
        """
        Watch for execution status changes in real-time.
        
        Args:
            interval: Polling interval in seconds
            notify: Enable desktop notifications
        """
        print(f"Watching STRAF executions (polling every {interval}s)...")
        print("Press Ctrl+C to stop\n")
        
        last_check = datetime.now()
        
        try:
            while True:
                # Check for newly completed executions
                completed = self.get_completed_executions(since=last_check)
                
                for exec_info in completed:
                    self._notify_completion(exec_info, notify)
                
                # Update last check time
                last_check = datetime.now()
                
                # Show current status
                self.print_status()
                
                # Sleep
                time.sleep(interval)
                
                # Clear screen for next update
                if sys.platform == 'win32':
                    os.system('cls')
                else:
                    os.system('clear')
                    
        except KeyboardInterrupt:
            print("\n\nStopped watching")
    
    def _notify_completion(self, exec_info: Dict, desktop_notify: bool = False):
        """
        Notify about completed execution.
        
        Args:
            exec_info: Execution info dictionary
            desktop_notify: Enable desktop notifications
        """
        status = exec_info.get('status')
        skill = exec_info.get('skill_or_command', 'unknown')
        exec_type = exec_info.get('execution_type', 'unknown')
        timestamp = exec_info.get('timestamp', 'unknown')
        
        # Terminal notification
        if status == 'complete':
            print(f"\n✅ \033[92m[COMPLETED]\033[0m {exec_type}: {skill} ({timestamp})")
            
            # Show results file if available
            results_file = exec_info.get('results_file')
            if results_file:
                print(f"   Results: {results_file}")
        else:
            error = exec_info.get('error', 'Unknown error')
            print(f"\n❌ \033[91m[FAILED]\033[0m {exec_type}: {skill} ({timestamp})")
            print(f"   Error: {error}")
        
        # Desktop notification (if enabled and available)
        if desktop_notify:
            try:
                self._send_desktop_notification(status, skill, exec_type)
            except Exception as e:
                print(f"Warning: Could not send desktop notification: {e}", file=sys.stderr)
    
    @staticmethod
    def _send_desktop_notification(status: str, skill: str, exec_type: str):
        """
        Send desktop notification (Windows only for now).
        
        Args:
            status: Execution status (complete/failed)
            skill: Skill or command name
            exec_type: Execution type
        """
        if sys.platform == 'win32':
            try:
                from win10toast import ToastNotifier
                toaster = ToastNotifier()
                
                title = "STRAF Execution Complete" if status == 'complete' else "STRAF Execution Failed"
                message = f"{exec_type}: {skill}"
                
                toaster.show_toast(
                    title,
                    message,
                    duration=10,
                    threaded=True
                )
            except ImportError:
                # win10toast not available
                pass


def main():
    """Command-line interface"""
    parser = argparse.ArgumentParser(
        description="Monitor STRAF/Strands execution status"
    )
    parser.add_argument(
        '--watch',
        action='store_true',
        help='Watch mode - continuously monitor for changes'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=5,
        help='Polling interval in seconds (default: 5)'
    )
    parser.add_argument(
        '--notify',
        action='store_true',
        help='Enable desktop notifications (requires win10toast on Windows)'
    )
    parser.add_argument(
        '--project-root',
        type=Path,
        help='Project root directory (auto-detected if not specified)'
    )
    
    args = parser.parse_args()
    
    # Create watcher
    watcher = ExecutionWatcher(project_root=args.project_root)
    
    if args.watch:
        # Watch mode
        watcher.watch(interval=args.interval, notify=args.notify)
    else:
        # Single status check
        watcher.print_status()
        
        # Show recent completions
        recent = watcher.get_completed_executions()
        if recent:
            print(f"\n{'='*80}")
            print(f"RECENT COMPLETIONS (Last 5)")
            print(f"{'='*80}\n")
            
            for exec_info in recent[:5]:
                status = exec_info.get('status')
                skill = exec_info.get('skill_or_command', 'unknown')
                exec_type = exec_info.get('execution_type', 'unknown')
                completed_at = exec_info.get('completed_at', 'unknown')
                description = exec_info.get('description', '')
                
                icon = "✅" if status == 'complete' else "❌"
                color = "\033[92m" if status == 'complete' else "\033[91m"
                
                print(f"{icon} {color}[{exec_type.upper()}]\033[0m {skill}")
                
                # Show description if available
                if description:
                    print(f"   📝 {description}")
                
                print(f"   Completed: {completed_at}")
                
                if status == 'failed':
                    error = exec_info.get('error', 'Unknown error')
                    print(f"   Error: {error}")
                
                print()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
