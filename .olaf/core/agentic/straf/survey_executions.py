"""
Survey all spawned STRAF agent executions.

This utility scans the tracking directory for all spawned executions and displays
their current status in a summary table. Useful for monitoring multiple concurrent
STRAF executions.

Usage:
    python survey_executions.py [--show-complete] [--show-failed] [--detailed]
    
    --show-complete: Include completed executions in the survey
    --show-failed: Include failed/stopped executions in the survey
    --detailed: Show full parameter details for each execution
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional


def get_tracking_directory() -> Path:
    """Get the tracking directory path."""
    script_dir = Path(__file__).parent.resolve()
    # script_dir is .olaf/core/agentic/straf, so go up 4 levels to workspace root
    workspace_root = script_dir.parent.parent.parent.parent
    tracking_dir = workspace_root / ".olaf" / "work" / "staging" / "straf" / "tracking"
    return tracking_dir


def get_results_directory() -> Path:
    """Get the results directory path."""
    script_dir = Path(__file__).parent.resolve()
    # script_dir is .olaf/core/agentic/straf, so go up 4 levels to workspace root
    workspace_root = script_dir.parent.parent.parent.parent
    results_dir = workspace_root / ".olaf" / "work" / "staging" / "straf" / "logs"
    return results_dir


def is_process_running(pid: int) -> bool:
    """Check if a process with given PID is running."""
    try:
        if sys.platform == "win32":
            result = subprocess.run(
                ["powershell", "-Command", f"Get-Process -Id {pid} -ErrorAction SilentlyContinue"],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        else:
            result = subprocess.run(
                ["ps", "-p", str(pid)],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
    except Exception:
        return False


def check_results_file(execution_id: str, results_dir: Path) -> Optional[Path]:
    """Check if results file exists for this execution."""
    # Extract timestamp from execution_id (format: YYYYMMDD-HHMMSS-XXXX)
    parts = execution_id.split('-')
    if len(parts) >= 2:
        date_part = parts[0]  # YYYYMMDD
        time_part = parts[1]  # HHMMSS
        
        # Look for results file with matching timestamp pattern
        pattern = f"olaf-strands-results-{date_part}-{time_part}*.md"
        matches = list(results_dir.glob(pattern))
        if matches:
            return matches[0]
    return None


def extract_generated_files(results_file: Path) -> List[str]:
    """Extract list of generated files from results file."""
    if not results_file or not results_file.exists():
        return []
    
    try:
        with open(results_file, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
        
        generated_files = []
        
        # Look for common patterns indicating file generation
        patterns = [
            r'\*\*File saved as\*\*:\s*[`"]?([^`"\n]+)[`"]?',
            r'File saved:\s+[`"]?([^`"\n]+)[`"]?',
            r'(?:saved|written|created|generated)\s+(?:to|as|in):\s*[`"]?([^`"\n]+\.(?:md|py|json|txt|yml|yaml|pdf|docx))[`"]?',
            r'(?:output|result)(?:\s+file)?:?\s+[`"]?([^`"\n]+\.(?:md|py|json|txt|yml|yaml))[`"]?',
            r'Created:\s+[`"]?([^`"\n]+)[`"]?',
            r'→\s+[`"]?([^`"\n]+\.(?:md|py|json|txt|yml|yaml))[`"]?',
            r'Saved to:\s+[`"]?([^`"\n]+)[`"]?',
            r'\*\*Report Location\*\*[^\n]*\n[^\n]*\*\*File saved[^:]*:\s*[`"]?([^`"\n]+)[`"]?',
        ]
        
        import re
        for pattern in patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                file_path = match.group(1).strip()
                # Clean up the path
                file_path = file_path.replace('\\', '/').strip('`"\'*').strip()
                if file_path and file_path not in generated_files and not file_path.startswith('http'):
                    generated_files.append(file_path)
        
        return generated_files
    
    except Exception:
        return []


def get_execution_status(tracking_file: Path) -> Dict:
    """Get status information for a single execution."""
    try:
        with open(tracking_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        execution_id = data.get('execution_id', 'unknown')
        pid = data.get('pid')
        skill = data.get('skill', 'unknown')
        started_at = data.get('started_at', 'unknown')
        parameters = data.get('parameters', {})
        
        # Check if process is running
        process_running = is_process_running(pid) if pid else False
        
        # Check for results file
        results_dir = get_results_directory()
        results_file = check_results_file(execution_id, results_dir)
        
        # Extract generated files from results
        generated_files = extract_generated_files(results_file) if results_file else []
        
        # Determine status
        if results_file:
            status = "COMPLETE"
            status_emoji = "✅"
        elif process_running:
            status = "RUNNING"
            status_emoji = "🔄"
        elif pid:
            status = "STOPPED"
            status_emoji = "⚠️"
        else:
            status = "FAILED"
            status_emoji = "❌"
        
        # Calculate elapsed time
        elapsed = "N/A"
        try:
            start_time = datetime.fromisoformat(started_at)
            if results_file:
                # Use file modification time as completion time
                end_time = datetime.fromtimestamp(results_file.stat().st_mtime)
            else:
                end_time = datetime.now()
            elapsed_seconds = (end_time - start_time).total_seconds()
            elapsed = f"{elapsed_seconds:.1f}s"
        except Exception:
            pass
        
        return {
            'execution_id': execution_id,
            'skill': skill,
            'status': status,
            'status_emoji': status_emoji,
            'pid': pid,
            'started_at': started_at,
            'elapsed': elapsed,
            'parameters': parameters,
            'results_file': results_file,
            'generated_files': generated_files,
            'process_running': process_running
        }
    
    except Exception as e:
        return {
            'execution_id': tracking_file.stem.replace('execution-', ''),
            'skill': 'ERROR',
            'status': 'ERROR',
            'status_emoji': '❌',
            'error': str(e)
        }


def format_parameters(params: Dict, detailed: bool = False) -> str:
    """Format parameters for display."""
    if not params:
        return "None"
    
    if detailed:
        items = [f"{k}={v}" for k, v in params.items()]
        return ", ".join(items)
    else:
        # Show only count for brief view
        return f"{len(params)} params"


def survey_executions(show_complete: bool = False, show_failed: bool = False, detailed: bool = False):
    """Survey all spawned STRAF executions."""
    tracking_dir = get_tracking_directory()
    
    if not tracking_dir.exists():
        print(f"❌ Tracking directory not found: {tracking_dir}")
        return
    
    # Get all tracking files
    tracking_files = list(tracking_dir.glob("execution-*.json"))
    
    if not tracking_files:
        print(f"📭 No executions found in {tracking_dir}")
        return
    
    print(f"\n🔍 STRAF Execution Survey")
    print(f"📂 Tracking Directory: {tracking_dir}")
    print(f"📊 Total Executions Found: {len(tracking_files)}\n")
    
    # Collect all execution statuses
    executions = []
    for tracking_file in sorted(tracking_files, key=lambda x: x.name, reverse=True):
        status = get_execution_status(tracking_file)
        executions.append(status)
    
    # Filter based on flags
    filtered_executions = []
    for execution in executions:
        status = execution.get('status', 'UNKNOWN')
        
        if status == 'RUNNING':
            filtered_executions.append(execution)
        elif status == 'COMPLETE' and show_complete:
            filtered_executions.append(execution)
        elif status in ['STOPPED', 'FAILED', 'ERROR'] and show_failed:
            filtered_executions.append(execution)
    
    if not filtered_executions:
        print("ℹ️  No executions match the filter criteria.")
        print("   Use --show-complete to include completed executions")
        print("   Use --show-failed to include failed/stopped executions\n")
        
        # Show summary counts
        running_count = sum(1 for e in executions if e.get('status') == 'RUNNING')
        complete_count = sum(1 for e in executions if e.get('status') == 'COMPLETE')
        failed_count = sum(1 for e in executions if e.get('status') in ['STOPPED', 'FAILED', 'ERROR'])
        
        print(f"📈 Summary:")
        print(f"   🔄 Running: {running_count}")
        print(f"   ✅ Complete: {complete_count}")
        print(f"   ⚠️  Failed/Stopped: {failed_count}\n")
        return
    
    # Display table header
    if detailed:
        print(f"{'Status':<8} {'Execution ID':<25} {'Skill':<30} {'PID':<8} {'Elapsed':<12} {'Parameters'}")
        print("-" * 150)
    else:
        print(f"{'Status':<8} {'Execution ID':<25} {'Skill':<30} {'PID':<8} {'Elapsed':<12} {'Params'}")
        print("-" * 110)
    
    # Display executions
    for execution in filtered_executions:
        status_display = f"{execution['status_emoji']} {execution['status']}"
        execution_id = execution.get('execution_id', 'unknown')[:23]
        skill = execution.get('skill', 'unknown')[:28]
        pid = str(execution.get('pid', 'N/A'))[:6]
        elapsed = execution.get('elapsed', 'N/A')[:10]
        params = format_parameters(execution.get('parameters', {}), detailed)
        
        if detailed:
            print(f"{status_display:<8} {execution_id:<25} {skill:<30} {pid:<8} {elapsed:<12} {params}")
            
            # Show generated files if any
            generated_files = execution.get('generated_files', [])
            if generated_files:
                print(f"         📄 Generated Files:")
                for gen_file in generated_files[:5]:  # Show max 5 files
                    print(f"            • {gen_file}")
                if len(generated_files) > 5:
                    print(f"            ... and {len(generated_files) - 5} more")
        else:
            params_brief = params[:20]
            print(f"{status_display:<8} {execution_id:<25} {skill:<30} {pid:<8} {elapsed:<12} {params_brief}")
    
    print()
    
    # Show summary
    running_count = sum(1 for e in filtered_executions if e.get('status') == 'RUNNING')
    complete_count = sum(1 for e in filtered_executions if e.get('status') == 'COMPLETE')
    failed_count = sum(1 for e in filtered_executions if e.get('status') in ['STOPPED', 'FAILED', 'ERROR'])
    
    print(f"📊 Displayed: {len(filtered_executions)} executions")
    if running_count > 0:
        print(f"   🔄 Running: {running_count}")
    if complete_count > 0:
        print(f"   ✅ Complete: {complete_count}")
    if failed_count > 0:
        print(f"   ⚠️  Failed/Stopped: {failed_count}")
    print()
    
    # Show next steps for running executions
    if running_count > 0:
        print("💡 To monitor a specific execution:")
        running_exec = next((e for e in filtered_executions if e.get('status') == 'RUNNING'), None)
        if running_exec:
            print(f"   python monitor_execution.py --execution-id \"{running_exec['execution_id']}\"")
        print()


def main():
    # Fix Windows console encoding for emojis
    if sys.platform == "win32":
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    
    parser = argparse.ArgumentParser(
        description="Survey all spawned STRAF agent executions",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Show only running executions (default)
  python survey_executions.py
  
  # Show running and completed executions
  python survey_executions.py --show-complete
  
  # Show all executions including failed
  python survey_executions.py --show-complete --show-failed
  
  # Show detailed parameter information
  python survey_executions.py --detailed --show-complete
        """
    )
    
    parser.add_argument(
        '--show-complete',
        action='store_true',
        help='Include completed executions in the survey'
    )
    
    parser.add_argument(
        '--show-failed',
        action='store_true',
        help='Include failed/stopped executions in the survey'
    )
    
    parser.add_argument(
        '--detailed',
        action='store_true',
        help='Show full parameter details for each execution'
    )
    
    args = parser.parse_args()
    
    try:
        survey_executions(
            show_complete=args.show_complete,
            show_failed=args.show_failed,
            detailed=args.detailed
        )
    except KeyboardInterrupt:
        print("\n\n⚠️  Survey interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error surveying executions: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
