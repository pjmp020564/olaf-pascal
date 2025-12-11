#!/usr/bin/env python3
"""
Monitor Queue Status - Watch Mode

Shows current execution queue status in a compact format.
Watches every 10 seconds by default.
"""

import sys
import time
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / ".olaf/core/agentic/common"))

from execution_queue import ExecutionQueue


def quick_status(clear_screen=False):
    """Show quick queue status."""
    if clear_screen:
        # Clear screen for cleaner watch mode
        import os
        os.system('cls' if os.name == 'nt' else 'clear')
    
    queue = ExecutionQueue(max_concurrent=3, project_root=project_root)
    status = queue.get_status()
    
    print(f"\n{'='*80}")
    print(f"🔄 Queue Status - {datetime.now().strftime('%H:%M:%S')}")
    print(f"{'='*80}")
    print(f"Running: {status['running_count']}/{status['max_concurrent']} | Queued: {status['queue_size']} | Available slots: {status['available_slots']}")
    
    if status['running_count'] > 0:
        print(f"\n✅ Running Tasks:")
        locks_dir = project_root / ".olaf/work/staging/straf/locks"
        for lock_file in sorted(locks_dir.glob("execution-*.lock")):
            import json
            try:
                lock_data = json.loads(lock_file.read_text(encoding='utf-8'))
                elapsed = ""
                if 'started_at' in lock_data:
                    try:
                        start_time = datetime.fromisoformat(lock_data['started_at'])
                        elapsed_seconds = (datetime.now() - start_time).total_seconds()
                        elapsed = f" (running {int(elapsed_seconds)}s)"
                    except:
                        pass
                print(f"   • [{lock_data['execution_type']}] PID {lock_data['pid']}: {lock_data['skill_or_command']}{elapsed}")
            except Exception as e:
                print(f"   • {lock_file.name}: Error reading ({e})")
    else:
        print(f"\n✅ No tasks currently running")
    
    if status['queued_executions']:
        print(f"\n⏳ Queued Tasks:")
        for item in status['queued_executions']:
            print(f"   #{item['position']}: {item['description']}")
    else:
        print(f"\n⏳ No tasks queued")
    
    print(f"\n{'='*80}")


def watch_mode(interval=10):
    """Watch queue status continuously."""
    print(f"Starting watch mode (refresh every {interval} seconds)")
    print("Press Ctrl+C to stop\n")
    
    iteration = 0
    try:
        while True:
            quick_status(clear_screen=(iteration > 0))
            
            # Try to process queue
            queue = ExecutionQueue(max_concurrent=3, project_root=project_root)
            started = queue.process_queue()
            if started > 0:
                print(f"🚀 Auto-started {started} task(s) from queue")
            
            iteration += 1
            print(f"\nNext refresh in {interval}s... (Ctrl+C to stop)")
            time.sleep(interval)
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Watch mode stopped")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Monitor execution queue status")
    parser.add_argument('--watch', action='store_true', help='Watch mode (refresh every 10s)')
    parser.add_argument('--interval', type=int, default=10, help='Watch interval in seconds (default: 10)')
    
    args = parser.parse_args()
    
    try:
        if args.watch:
            watch_mode(interval=args.interval)
        else:
            quick_status()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
