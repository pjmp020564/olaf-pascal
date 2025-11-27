"""
Unified execution tracker for all STRAF/Strands executions.

Provides real-time status tracking via lock files for spawned processes.
Works across all execution types: spawned, direct, and STRAF CLI.
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

# Import workspace utilities
sys.path.insert(0, str(Path(__file__).parent.parent / "straf-cli"))
try:
    from utils.workspace import get_workspace_work_dir
    WORKSPACE_UTIL_AVAILABLE = True
except ImportError:
    WORKSPACE_UTIL_AVAILABLE = False


class ExecutionTracker:
    """
    Universal execution tracking for all STRAF/Strands executions.
    
    Creates both:
    1. Lock file (.lock) for real-time status monitoring
    2. Tracking file (.json) for execution history
    
    Usage:
        tracker = ExecutionTracker(
            execution_type="spawned",
            skill_or_command="search-and-learn",
            parameters={"topic": "python asyncio"}
        )
        
        try:
            # ... execution code ...
            tracker.mark_complete()
        except Exception as e:
            tracker.mark_failed(str(e))
            raise
    """
    
    def __init__(
        self, 
        execution_type: str, 
        skill_or_command: str, 
        parameters: Optional[Dict[str, Any]] = None,
        timestamp: Optional[str] = None,
        description: Optional[str] = None
    ):
        """
        Initialize execution tracker.
        
        Args:
            execution_type: "spawned", "direct", or "straf-cli"
            skill_or_command: Skill name or CLI command
            parameters: Execution parameters/arguments
            timestamp: Optional timestamp (auto-generated if not provided)
            description: Optional human-readable description of what's being worked on
        """
        self.execution_type = execution_type
        self.skill_or_command = skill_or_command
        
        # Generate or use provided timestamp
        if timestamp:
            self.timestamp = timestamp
        else:
            self.timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")[:-3]
        
        # Setup directories using workspace utility if available
        if WORKSPACE_UTIL_AVAILABLE:
            work_dir = get_workspace_work_dir("staging/straf")
            self.tracking_dir = work_dir / "tracking"
            self.locks_dir = work_dir / "locks"
        else:
            # Fallback to old method
            self.tracking_dir = self._get_project_root() / ".olaf/work/staging/straf/tracking"
            self.locks_dir = self._get_project_root() / ".olaf/work/staging/straf/locks"
        
        self.tracking_dir.mkdir(parents=True, exist_ok=True)
        self.locks_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate human-readable description if not provided
        if description is None:
            description = self._generate_description(skill_or_command, parameters)
        
        # Initialize tracking data
        self.tracking = {
            "execution_type": execution_type,
            "skill_or_command": skill_or_command,
            "description": description,
            "started_at": datetime.now().isoformat(),
            "status": "running",
            "pid": os.getpid(),
            "timestamp": self.timestamp,
            "parameters": parameters or {}
        }
        
        # File paths
        self.tracking_file = self.tracking_dir / f"execution-{self.timestamp}.json"
        self.lock_file = self.locks_dir / f"execution-{self.timestamp}.lock"
        
        # Create initial files
        self._save()
        self._create_lock()
    
    def _get_project_root(self) -> Path:
        """Find project root by looking for .olaf directory."""
        current = Path.cwd()
        
        # Check current directory first
        if (current / ".olaf").exists():
            return current
        
        # Check parent directories
        for parent in current.parents:
            if (parent / ".olaf").exists():
                return parent
        
        # Fallback to current directory
        return current
    
    def _generate_description(self, skill_or_command: str, parameters: Optional[Dict[str, Any]]) -> str:
        """
        Generate human-readable description from skill and parameters.
        
        Args:
            skill_or_command: Skill name or command
            parameters: Execution parameters
            
        Returns:
            Human-readable description string
        """
        # Start with skill/command name
        description_parts = [skill_or_command.replace('-', ' ').replace('_', ' ').title()]
        
        # Add key parameter info if available
        if parameters:
            # Common parameter keys that describe what's being worked on
            key_params = [
                'learning_objective', 'topic', 'subject',
                'file', 'path', 'module', 'component',
                'target', 'goal', 'objective',
                'query', 'search', 'question'
            ]
            
            for key in key_params:
                if key in parameters and parameters[key]:
                    value = str(parameters[key])
                    # Truncate long values
                    if len(value) > 60:
                        value = value[:57] + "..."
                    description_parts.append(f"[{value}]")
                    break  # Only add first matching key
        
        return " - ".join(description_parts)
    
    def _save(self):
        """Save tracking data to JSON file."""
        self.tracking_file.write_text(json.dumps(self.tracking, indent=2), encoding='utf-8')
    
    def _create_lock(self):
        """Create lock file with current status."""
        lock_data = {
            "status": self.tracking["status"],
            "pid": self.tracking["pid"],
            "execution_type": self.execution_type,
            "skill_or_command": self.skill_or_command,
            "started_at": self.tracking["started_at"],
            "timestamp": self.timestamp
        }
        self.lock_file.write_text(json.dumps(lock_data, indent=2), encoding='utf-8')
    
    def _update_lock(self):
        """Update lock file with current status."""
        if self.lock_file.exists():
            lock_data = json.loads(self.lock_file.read_text(encoding='utf-8'))
            lock_data["status"] = self.tracking["status"]
            
            if "completed_at" in self.tracking:
                lock_data["completed_at"] = self.tracking["completed_at"]
            if "error" in self.tracking:
                lock_data["error"] = self.tracking["error"]
            
            self.lock_file.write_text(json.dumps(lock_data, indent=2), encoding='utf-8')
    
    def _remove_lock(self):
        """Remove lock file when execution completes or fails."""
        if self.lock_file.exists():
            try:
                self.lock_file.unlink()
            except Exception as e:
                # Don't fail the execution if we can't remove the lock
                print(f"Warning: Could not remove lock file: {e}", file=sys.stderr)
    
    def update_progress(self, progress_info: Dict[str, Any]):
        """
        Update execution progress (e.g., current task, percentage complete).
        
        Args:
            progress_info: Dictionary with progress details (e.g., {"current_task": "Task 3", "percent": 30})
        """
        self.tracking["progress"] = progress_info
        self._save()
        self._update_lock()
    
    def mark_complete(self, results_file: Optional[str] = None):
        """
        Mark execution as complete.
        
        Args:
            results_file: Optional path to results file
        """
        self.tracking["status"] = "complete"
        self.tracking["completed_at"] = datetime.now().isoformat()
        
        if results_file:
            self.tracking["results_file"] = str(results_file)
        
        self._save()
        self._update_lock()
        self._remove_lock()
    
    def mark_failed(self, error: str):
        """
        Mark execution as failed.
        
        Args:
            error: Error message or exception string
        """
        self.tracking["status"] = "failed"
        self.tracking["completed_at"] = datetime.now().isoformat()
        self.tracking["error"] = str(error)
        
        self._save()
        self._update_lock()
        self._remove_lock()
    
    def get_status(self) -> Dict[str, Any]:
        """Get current tracking status."""
        return self.tracking.copy()
    
    @staticmethod
    def list_running_executions() -> list:
        """
        List all currently running executions by checking lock files.
        
        Returns:
            List of dictionaries with execution info
        """
        try:
            project_root = ExecutionTracker._get_project_root_static()
            locks_dir = project_root / ".olaf/work/staging/straf/locks"
            
            if not locks_dir.exists():
                return []
            
            running = []
            for lock_file in locks_dir.glob("execution-*.lock"):
                try:
                    lock_data = json.loads(lock_file.read_text(encoding='utf-8'))
                    running.append(lock_data)
                except Exception as e:
                    print(f"Warning: Could not read lock file {lock_file}: {e}", file=sys.stderr)
            
            return running
        except Exception as e:
            print(f"Error listing running executions: {e}", file=sys.stderr)
            return []
    
    @staticmethod
    def _get_project_root_static() -> Path:
        """Static version of _get_project_root for class methods."""
        current = Path.cwd()
        
        if (current / ".olaf").exists():
            return current
        
        for parent in current.parents:
            if (parent / ".olaf").exists():
                return parent
        
        return current


def get_running_executions() -> list:
    """
    Convenience function to get all running executions.
    
    Returns:
        List of running execution info dictionaries
    """
    return ExecutionTracker.list_running_executions()


if __name__ == "__main__":
    # Test the tracker
    print("Testing ExecutionTracker...")
    
    tracker = ExecutionTracker(
        execution_type="test",
        skill_or_command="test-skill",
        parameters={"test_param": "test_value"}
    )
    
    print(f"Created tracker with timestamp: {tracker.timestamp}")
    print(f"Lock file: {tracker.lock_file}")
    print(f"Tracking file: {tracker.tracking_file}")
    
    # List running
    running = ExecutionTracker.list_running_executions()
    print(f"\nRunning executions: {len(running)}")
    for r in running:
        print(f"  - {r['skill_or_command']} (PID {r['pid']}, {r['execution_type']})")
    
    # Mark complete
    tracker.mark_complete()
    print(f"\nMarked complete. Lock file removed: {not tracker.lock_file.exists()}")
