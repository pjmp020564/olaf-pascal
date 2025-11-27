#!/usr/bin/env python3
"""
STRAF Execution Lister - Shows all spawned STRAF executions and their status
"""

import json
import sys
from pathlib import Path
from datetime import datetime
import subprocess


def get_process_status(pid: int) -> str:
    """Check if process is running"""
    try:
        if sys.platform == "win32":
            result = subprocess.run(
                ["powershell", "-Command", f"Get-Process -Id {pid} -ErrorAction SilentlyContinue"],
                capture_output=True,
                text=True,
                timeout=2
            )
            return "RUNNING" if result.stdout.strip() else "STOPPED"
        else:
            result = subprocess.run(
                ["ps", "-p", str(pid)],
                capture_output=True,
                text=True,
                timeout=2
            )
            return "RUNNING" if str(pid) in result.stdout else "STOPPED"
    except Exception:
        return "UNKNOWN"


def find_results_file(execution_id: str, logs_dir: Path, started_at: str) -> str:
    """Find results file for execution - may be ±2 seconds from spawn time"""
    # Extract timestamp from execution_id (format: YYYYMMDD-HHMMSS-mmm)
    parts = execution_id.split('-')
    if len(parts) >= 3:
        # Try exact match first
        timestamp_pattern = f"{parts[0]}-{parts[1]}"
        results_files = list(logs_dir.glob(f"olaf-strands-results-{timestamp_pattern}-*.md"))
        if results_files:
            return str(results_files[0].name)
        
        # Try ±2 seconds (background spawn may be 1-2 seconds later)
        try:
            dt = datetime.fromisoformat(started_at)
            for offset in [1, 2, -1, -2]:
                adjusted = dt.timestamp() + offset
                adj_dt = datetime.fromtimestamp(adjusted)
                adj_pattern = adj_dt.strftime("%Y%m%d-%H%M%S")
                results_files = list(logs_dir.glob(f"olaf-strands-results-{adj_pattern}-*.md"))
                if results_files:
                    return str(results_files[0].name)
        except:
            pass
    return None


def list_all_executions(show_completed: bool = True, show_stopped: bool = True):
    """List all STRAF executions from tracking directory"""
    
    tracking_dir = Path.cwd() / ".olaf/work/staging/straf/tracking"
    logs_dir = Path.cwd() / ".olaf/work/staging/straf/logs"
    
    if not tracking_dir.exists():
        print("❌ No tracking directory found")
        return
    
    tracking_files = sorted(tracking_dir.glob("execution-*.json"), key=lambda x: x.stat().st_mtime, reverse=True)
    
    if not tracking_files:
        print("📭 No executions found")
        return
    
    print("\n" + "="*100)
    print("🚀 STRAF EXECUTION STATUS")
    print("="*100)
    print(f"{'ID':<25} {'SKILL':<25} {'STATUS':<12} {'PID':<8} {'STARTED':<20} {'RESULTS':<20}")
    print("-"*100)
    
    running_count = 0
    completed_count = 0
    stopped_count = 0
    
    for tracking_file in tracking_files:
        try:
            tracking = json.loads(tracking_file.read_text())
            
            execution_id = tracking.get("timestamp", "unknown")
            skill = tracking.get("skill", "unknown")
            pid = tracking.get("pid", 0)
            started_at = tracking.get("started_at", "")
            
            # Shorten skill name if too long
            if len(skill) > 24:
                skill = skill[:21] + "..."
            
            # Format started time
            try:
                dt = datetime.fromisoformat(started_at)
                started_str = dt.strftime("%Y-%m-%d %H:%M:%S")
            except:
                started_str = started_at[:19] if started_at else "unknown"
            
            # Check process status
            process_status = get_process_status(pid)
            
            # Check for results
            results_file = find_results_file(execution_id, logs_dir, started_at)
            
            if results_file:
                status = "✅ COMPLETE"
                completed_count += 1
                if not show_completed:
                    continue
            elif process_status == "RUNNING":
                status = "🔄 RUNNING"
                running_count += 1
            else:
                status = "⏹️  STOPPED"
                stopped_count += 1
                if not show_stopped:
                    continue
            
            results_display = results_file[:18] + "..." if results_file and len(results_file) > 18 else (results_file or "-")
            
            print(f"{execution_id:<25} {skill:<25} {status:<12} {pid:<8} {started_str:<20} {results_display:<20}")
            
        except Exception as e:
            print(f"⚠️  Error reading {tracking_file.name}: {e}")
    
    print("-"*100)
    print(f"📊 Summary: {running_count} running, {completed_count} completed, {stopped_count} stopped")
    print("="*100 + "\n")
    
    # Show command hints
    if running_count > 0:
        print("💡 Monitor specific execution: python .olaf/core/agentic/straf/monitor_execution.py --execution-id <ID>")
    if completed_count > 0:
        print("💡 View results: code .olaf/work/staging/straf/logs/<results-file>")
    print()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="List all STRAF executions")
    parser.add_argument('--running-only', action='store_true', help='Show only running executions')
    parser.add_argument('--completed-only', action='store_true', help='Show only completed executions')
    parser.add_argument('--active-only', action='store_true', help='Hide stopped executions without results')
    
    args = parser.parse_args()
    
    show_completed = not args.running_only
    show_stopped = not (args.completed_only or args.active_only)
    
    list_all_executions(show_completed=show_completed, show_stopped=show_stopped)


if __name__ == "__main__":
    main()
