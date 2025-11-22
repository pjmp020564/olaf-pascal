#!/usr/bin/env python3
"""
STRAF Execution Monitor - Watches spawned execution and alerts when complete
"""

import argparse
import json
import time
import sys
from pathlib import Path
from datetime import datetime


def check_execution_status(execution_id: str, tracking_dir: Path) -> dict:
    """
    Check if execution is complete by looking for results file.
    """
    tracking_file = tracking_dir / f"execution-{execution_id}.json"
    
    if not tracking_file.exists():
        return {"status": "not_found", "message": "Tracking file not found"}
    
    tracking = json.loads(tracking_file.read_text())
    pid = tracking.get("pid")
    
    # Check for results file in logs
    logs_dir = Path.cwd() / ".olaf/work/staging/straf/logs"
    timestamp_part = execution_id.split('-')[0] + '-' + execution_id.split('-')[1]
    
    results_file = logs_dir / f"olaf-strands-results-{timestamp_part}-*.md"
    results_files = list(logs_dir.glob(f"olaf-strands-results-{timestamp_part}-*.md"))
    
    if results_files:
        return {
            "status": "complete",
            "message": "Execution complete!",
            "results_file": str(results_files[0]),
            "tracking": tracking
        }
    
    # Check if process is still running
    import subprocess
    try:
        if sys.platform == "win32":
            result = subprocess.run(
                ["powershell", "-Command", f"Get-Process -Id {pid} -ErrorAction SilentlyContinue"],
                capture_output=True,
                text=True
            )
            if result.stdout.strip():
                return {
                    "status": "running",
                    "message": f"Process {pid} still running",
                    "tracking": tracking
                }
            else:
                return {
                    "status": "stopped",
                    "message": f"Process {pid} stopped but no results found",
                    "tracking": tracking
                }
        else:
            result = subprocess.run(
                ["ps", "-p", str(pid)],
                capture_output=True,
                text=True
            )
            if str(pid) in result.stdout:
                return {
                    "status": "running",
                    "message": f"Process {pid} still running",
                    "tracking": tracking
                }
            else:
                return {
                    "status": "stopped",
                    "message": f"Process {pid} stopped but no results found",
                    "tracking": tracking
                }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error checking process: {e}",
            "tracking": tracking
        }


def monitor_execution(execution_id: str, interval: int = 5, beep: bool = True):
    """
    Monitor execution until complete, then alert.
    """
    tracking_dir = Path.cwd() / ".olaf/work/staging/straf/tracking"
    
    print(f"🔍 Monitoring Execution: {execution_id}")
    print(f"⏱️  Check Interval: {interval} seconds")
    print(f"🔔 Beep on Complete: {'Yes' if beep else 'No'}")
    print(f"\n{'='*60}\n")
    
    start_time = datetime.now()
    check_count = 0
    
    try:
        while True:
            check_count += 1
            elapsed = (datetime.now() - start_time).total_seconds()
            
            status = check_execution_status(execution_id, tracking_dir)
            
            # Clear line and show status
            sys.stdout.write(f"\r[Check #{check_count} | {elapsed:.0f}s] Status: {status['status'].upper()} - {status['message']}")
            sys.stdout.flush()
            
            if status["status"] == "complete":
                print("\n\n" + "="*60)
                print("🎉 EXECUTION COMPLETE!")
                print("="*60)
                print(f"⏱️  Total Time: {elapsed:.0f} seconds ({elapsed/60:.1f} minutes)")
                print(f"📊 Results: {status['results_file']}")
                print(f"\nSkill: {status['tracking'].get('skill')}")
                print(f"Parameters: {status['tracking'].get('parameters')}")
                print("\n" + "="*60)
                
                if beep:
                    # Cross-platform beep
                    if sys.platform == "win32":
                        import winsound
                        for _ in range(3):
                            winsound.Beep(1000, 200)
                            time.sleep(0.1)
                    else:
                        print('\a')  # ASCII bell
                
                break
            
            elif status["status"] in ["stopped", "error", "not_found"]:
                print(f"\n\n⚠️ Execution stopped or error occurred")
                print(f"Status: {status['status']}")
                print(f"Message: {status['message']}")
                break
            
            # Still running, wait before next check
            time.sleep(interval)
            
    except KeyboardInterrupt:
        print(f"\n\n⚠️ Monitoring interrupted by user")
        print(f"Execution {execution_id} may still be running in background")


def main():
    parser = argparse.ArgumentParser(
        description='Monitor STRAF skill execution and alert when complete'
    )
    parser.add_argument(
        '--execution-id',
        required=True,
        help='Execution ID to monitor (e.g., 20251121-183114-1625)'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=5,
        help='Check interval in seconds (default: 5)'
    )
    parser.add_argument(
        '--no-beep',
        action='store_true',
        help='Disable beep alert on completion'
    )
    parser.add_argument(
        '--once',
        action='store_true',
        help='Check status once and exit (no monitoring loop)'
    )
    
    args = parser.parse_args()
    
    if args.once:
        # Single check mode
        tracking_dir = Path.cwd() / ".olaf/work/staging/straf/tracking"
        status = check_execution_status(args.execution_id, tracking_dir)
        
        print(f"Status: {status['status'].upper()}")
        print(f"Message: {status['message']}")
        
        if status['status'] == 'complete':
            print(f"Results: {status['results_file']}")
        
        sys.exit(0 if status['status'] == 'complete' else 1)
    else:
        # Continuous monitoring mode
        monitor_execution(
            args.execution_id,
            interval=args.interval,
            beep=not args.no_beep
        )


if __name__ == '__main__':
    main()
