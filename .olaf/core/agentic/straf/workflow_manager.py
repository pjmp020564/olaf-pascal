"""
Workflow Manager for Test Augmentation Pipeline

Manages:
- Branch creation at pipeline start
- Logging of entire pipeline chain
- Semaphore file for review and decision-making
- Cycle limits to prevent infinite loops
- Work directory structure in .olaf/work/staging/unit-test-and-fix/
"""

import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging


class WorkflowManager:
    """Manages the complete workflow lifecycle for test augmentation"""
    
    MAX_FIX_CYCLES = 2  # Maximum number of fix cycles per file
    
    def __init__(self, repo_path: Path, session_id: Optional[str] = None):
        self.repo_path = Path(repo_path)
        self.session_id = session_id or datetime.now().strftime("%Y%m%d-%H%M%S")
        
        # Work directory structure
        self.work_dir = self.repo_path / ".olaf" / "work" / "staging" / "unit-test-and-fix" / self.session_id
        self.logs_dir = self.work_dir / "logs"
        self.agent_logs_dir = self.work_dir / "agent-logs"
        self.results_dir = self.work_dir / "results"
        
        # Create directories
        self.work_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        self.agent_logs_dir.mkdir(exist_ok=True)
        self.results_dir.mkdir(exist_ok=True)
        
        # Setup logging first (before semaphore init that uses logger)
        self.log_file = self.logs_dir / "pipeline.log"
        self._setup_logging()
        
        # Initialize semaphore file
        self.semaphore_file = self.work_dir / "semaphore.md"
        self._init_semaphore()
        
        # Track state
        self.branch_name = None
        self.start_time = datetime.now()
        self.files_processed = []
        self.current_file = None
        self.current_file_cycles = {}
        
        self.logger.info(f"Workflow session {self.session_id} initialized")
        self.logger.info(f"Work directory: {self.work_dir}")
    
    def _setup_logging(self):
        """Setup logging for the pipeline"""
        self.logger = logging.getLogger(f"workflow_{self.session_id}")
        self.logger.setLevel(logging.INFO)
        
        # Prevent duplicate logging from propagating to root logger
        self.logger.propagate = False
        
        # Only add handlers if none exist yet (prevent duplicates on re-init)
        if not self.logger.handlers:
            # File handler
            fh = logging.FileHandler(self.log_file, encoding='utf-8')
            fh.setLevel(logging.INFO)
            
            # Console handler
            ch = logging.StreamHandler()
            ch.setLevel(logging.INFO)
            
            # Formatter
            formatter = logging.Formatter(
                '%(asctime)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            fh.setFormatter(formatter)
            ch.setFormatter(formatter)
            
            self.logger.addHandler(fh)
            self.logger.addHandler(ch)
    
    def _init_semaphore(self):
        """Initialize semaphore file for tracking progress and issues"""
        content = f"""# Test Augmentation Workflow Semaphore

**Session ID**: `{self.session_id}`  
**Started**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Status**: 🟡 IN PROGRESS

---

## Pipeline Configuration

- **Max Fix Cycles**: {self.MAX_FIX_CYCLES} cycles per file
- **Work Directory**: `.olaf/work/staging/unit-test-and-fix/{self.session_id}/`
- **Log File**: `logs/pipeline.log`

---

## Summary

- **Total Files Scheduled**: 0
- **Files Completed**: 0
- **Files Failed**: 0
- **Files Skipped**: 0

---

## File Processing Details

<!-- Each file will be added here as it's processed -->

---

## Issues & Blockers

<!-- Issues that prevented completion will be logged here -->

---

## Decision Required

⏸️ **Awaiting Review**: This workflow requires manual review to determine next steps.

### Review Checklist

- [ ] Review completed files in `results/` directory
- [ ] Check agent logs in `agent-logs/` directory
- [ ] Review pipeline log in `logs/pipeline.log`
- [ ] Examine issues and blockers above
- [ ] Decide: Merge branch or discard changes

### Actions

- **If Successful**: Merge branch `<branch-name>` to main
- **If Partial Success**: Cherry-pick successful changes
- **If Failed**: Close branch and review issues

---

**Last Updated**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
        self.semaphore_file.write_text(content, encoding='utf-8')
        self.logger.info(f"Semaphore file created: {self.semaphore_file}")
    
    def create_branch(self, prefix: str = "test-augmentation") -> str:
        """Create a new branch for this workflow session"""
        self.branch_name = f"{prefix}-{self.session_id}"
        
        try:
            # Check if we're in a git repo
            result = subprocess.run(
                ['git', 'rev-parse', '--git-dir'],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode != 0:
                self.logger.warning("Not in a git repository - skipping branch creation")
                self._update_semaphore(branch_status="⚠️ Not a git repository")
                return None
            
            # Create and checkout new branch
            result = subprocess.run(
                ['git', 'checkout', '-b', self.branch_name],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                self.logger.info(f"Created and checked out branch: {self.branch_name}")
                self._update_semaphore(branch_name=self.branch_name)
                return self.branch_name
            else:
                # Branch might already exist, try to checkout
                result = subprocess.run(
                    ['git', 'checkout', self.branch_name],
                    cwd=self.repo_path,
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                if result.returncode == 0:
                    self.logger.info(f"Checked out existing branch: {self.branch_name}")
                    self._update_semaphore(branch_name=self.branch_name)
                    return self.branch_name
                else:
                    self.logger.error(f"Failed to create/checkout branch: {result.stderr}")
                    self._update_semaphore(branch_status=f"❌ Failed: {result.stderr}")
                    return None
        
        except Exception as e:
            self.logger.error(f"Branch creation failed: {e}")
            self._update_semaphore(branch_status=f"❌ Error: {str(e)}")
            return None
    
    def log_agent_invocation(self, agent_name: str, prompt_file: str, 
                           context: str, result: Any) -> Path:
        """Log agent invocation details"""
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        log_file = self.agent_logs_dir / f"{agent_name}-{timestamp}.json"
        
        log_data = {
            "agent": agent_name,
            "timestamp": timestamp,
            "prompt_file": prompt_file,
            "context": context,
            "result": str(result)[:5000],  # Truncate large results
            "current_file": self.current_file
        }
        
        log_file.write_text(json.dumps(log_data, indent=2), encoding='utf-8')
        self.logger.info(f"Agent log saved: {log_file.name}")
        
        return log_file
    
    def start_file_processing(self, file_path: str):
        """Mark the start of processing for a file"""
        self.current_file = file_path
        self.current_file_cycles[file_path] = 0
        
        self.logger.info(f"="*60)
        self.logger.info(f"Starting processing: {file_path}")
        self.logger.info(f"="*60)
        
        self._update_semaphore(file_started=file_path)
    
    def increment_cycle(self, file_path: str) -> bool:
        """
        Increment cycle count for a file.
        Returns True if under limit, False if limit exceeded.
        """
        if file_path not in self.current_file_cycles:
            self.current_file_cycles[file_path] = 0
        
        self.current_file_cycles[file_path] += 1
        cycle_count = self.current_file_cycles[file_path]
        
        self.logger.info(f"File {file_path}: Cycle {cycle_count}/{self.MAX_FIX_CYCLES}")
        
        if cycle_count > self.MAX_FIX_CYCLES:
            self.logger.warning(f"File {file_path}: Exceeded max cycles ({self.MAX_FIX_CYCLES})")
            self._log_issue(
                file_path,
                f"Exceeded maximum fix cycles ({self.MAX_FIX_CYCLES})",
                "CYCLE_LIMIT"
            )
            return False
        
        return True
    
    def complete_file_processing(self, file_path: str, success: bool, 
                                details: Dict[str, Any]):
        """Mark completion of file processing"""
        self.files_processed.append({
            "file": file_path,
            "success": success,
            "cycles": self.current_file_cycles.get(file_path, 0),
            "details": details,
            "timestamp": datetime.now().isoformat()
        })
        
        status = "✅ SUCCESS" if success else "❌ FAILED"
        self.logger.info(f"{status}: {file_path}")
        
        # Save result to file
        result_file = self.results_dir / f"{Path(file_path).stem}-result.json"
        result_file.write_text(
            json.dumps({
                "file": file_path,
                "success": success,
                "cycles": self.current_file_cycles.get(file_path, 0),
                "details": details,
                "timestamp": datetime.now().isoformat()
            }, indent=2),
            encoding='utf-8'
        )
        
        self._update_semaphore(file_completed=file_path, success=success, details=details)
    
    def _log_issue(self, file_path: str, issue: str, issue_type: str):
        """Log an issue to the semaphore file"""
        self.logger.warning(f"Issue [{issue_type}] for {file_path}: {issue}")
        
        # Read current semaphore
        content = self.semaphore_file.read_text(encoding='utf-8')
        
        # Add issue to issues section
        issue_entry = f"\n### {file_path}\n\n"
        issue_entry += f"- **Type**: `{issue_type}`\n"
        issue_entry += f"- **Issue**: {issue}\n"
        issue_entry += f"- **Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        
        # Find issues section and append
        if "## Issues & Blockers" in content:
            parts = content.split("## Issues & Blockers")
            before = parts[0] + "## Issues & Blockers"
            after = parts[1]
            
            # Insert after the comment
            after_parts = after.split("---", 1)
            new_content = before + after_parts[0] + issue_entry + "\n---" + after_parts[1]
            
            self.semaphore_file.write_text(new_content, encoding='utf-8')
    
    def _update_semaphore(self, **kwargs):
        """Update semaphore file with new information"""
        content = self.semaphore_file.read_text(encoding='utf-8')
        
        # Update branch name
        if 'branch_name' in kwargs:
            content = content.replace(
                "**Status**: 🟡 IN PROGRESS",
                f"**Status**: 🟡 IN PROGRESS\n**Branch**: `{kwargs['branch_name']}`"
            )
        
        # Update branch status
        if 'branch_status' in kwargs:
            if "**Branch**:" not in content:
                content = content.replace(
                    "**Status**: 🟡 IN PROGRESS",
                    f"**Status**: 🟡 IN PROGRESS\n**Branch**: {kwargs['branch_status']}"
                )
        
        # Add file started
        if 'file_started' in kwargs:
            file_entry = f"\n### 🔄 {kwargs['file_started']}\n\n"
            file_entry += f"- **Started**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            file_entry += f"- **Status**: In Progress...\n"
            
            content = content.replace(
                "<!-- Each file will be added here as it's processed -->",
                f"<!-- Each file will be added here as it's processed -->\n{file_entry}"
            )
        
        # Update file completed
        if 'file_completed' in kwargs:
            file_path = kwargs['file_completed']
            success = kwargs.get('success', False)
            details = kwargs.get('details', {})
            
            status_icon = "✅" if success else "❌"
            
            # Find and replace the file entry
            file_marker = f"### 🔄 {file_path}"
            if file_marker in content:
                # Replace the entire entry
                new_entry = f"### {status_icon} {file_path}\n\n"
                new_entry += f"- **Started**: {details.get('start_time', 'N/A')}\n"
                new_entry += f"- **Completed**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                new_entry += f"- **Cycles**: {self.current_file_cycles.get(file_path, 0)}\n"
                new_entry += f"- **Status**: {'Success' if success else 'Failed'}\n"
                
                if details.get('tests_generated'):
                    new_entry += f"- **Tests Generated**: {details['tests_generated']}\n"
                if details.get('bugs_found'):
                    new_entry += f"- **Bugs Found**: {len(details['bugs_found'])}\n"
                if details.get('bugs_fixed'):
                    new_entry += f"- **Bugs Fixed**: {len(details['bugs_fixed'])}\n"
                
                # Replace in content
                lines = content.split('\n')
                new_lines = []
                skip_until_next_section = False
                
                for line in lines:
                    if file_marker in line:
                        new_lines.append(new_entry)
                        skip_until_next_section = True
                    elif skip_until_next_section and line.startswith('###'):
                        skip_until_next_section = False
                        new_lines.append(line)
                    elif not skip_until_next_section:
                        new_lines.append(line)
                
                content = '\n'.join(new_lines)
        
        # Update last updated timestamp
        if "**Last Updated**:" in content:
            import re
            content = re.sub(
                r'\*\*Last Updated\*\*: .*',
                f"**Last Updated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                content
            )
        
        self.semaphore_file.write_text(content, encoding='utf-8')
    
    def finalize(self, total_scheduled: int):
        """Finalize the workflow and update final status"""
        duration = datetime.now() - self.start_time
        
        completed = sum(1 for f in self.files_processed if f['success'])
        failed = sum(1 for f in self.files_processed if not f['success'])
        skipped = total_scheduled - len(self.files_processed)
        
        self.logger.info("="*60)
        self.logger.info("WORKFLOW FINALIZATION")
        self.logger.info("="*60)
        self.logger.info(f"Duration: {duration}")
        self.logger.info(f"Total scheduled: {total_scheduled}")
        self.logger.info(f"Completed: {completed}")
        self.logger.info(f"Failed: {failed}")
        self.logger.info(f"Skipped: {skipped}")
        
        # Update semaphore with final stats
        content = self.semaphore_file.read_text(encoding='utf-8')
        
        # Update status
        if failed == 0 and completed == total_scheduled:
            status = "🟢 COMPLETED SUCCESSFULLY"
        elif completed > 0:
            status = "🟡 PARTIALLY COMPLETED"
        else:
            status = "🔴 FAILED"
        
        content = content.replace("**Status**: 🟡 IN PROGRESS", f"**Status**: {status}")
        
        # Update summary
        content = content.replace(
            f"- **Total Files Scheduled**: 0\n- **Files Completed**: 0\n- **Files Failed**: 0\n- **Files Skipped**: 0",
            f"- **Total Files Scheduled**: {total_scheduled}\n"
            f"- **Files Completed**: {completed}\n"
            f"- **Files Failed**: {failed}\n"
            f"- **Files Skipped**: {skipped}\n"
            f"- **Duration**: {duration}"
        )
        
        self.semaphore_file.write_text(content, encoding='utf-8')
        
        self.logger.info(f"Workflow complete. Review semaphore: {self.semaphore_file}")
        self.logger.info(f"Branch: {self.branch_name}")
        
        print("\n" + "="*60)
        print("WORKFLOW COMPLETE")
        print("="*60)
        print(f"📋 Review semaphore file: {self.semaphore_file}")
        print(f"📁 Work directory: {self.work_dir}")
        print(f"🌿 Branch: {self.branch_name}")
        print("="*60)
