#!/usr/bin/env python3
"""
STRAF Skill Spawner - Autonomous Skill Execution
Analyzes skill requirements, gathers parameters, and spawns STRAF execution in background.
"""

import argparse
import subprocess
import json
import sys
from pathlib import Path
from datetime import datetime
import re


def extract_parameters_from_skill(skill_path: Path) -> dict:
    """
    Analyze skill file and extract required/optional parameters.
    """
    content = skill_path.read_text(encoding='utf-8')
    
    required_params = []
    optional_params = []
    tool_mode_hint = "minimal"
    timeout_hint = 600
    
    # Pattern 1: Explicit Input Parameters section
    param_section = re.search(r'## Input Parameters.*?(?=##|\Z)', content, re.DOTALL)
    if param_section:
        # Look for - **param_name**: type - description (REQUIRED)
        required_matches = re.findall(r'-\s+\*\*(\w+)\*\*:.*?\(REQUIRED\)', param_section.group())
        required_params.extend(required_matches)
        
        # Look for optional parameters
        optional_matches = re.findall(r'-\s+\*\*(\w+)\*\*:.*?\(OPTIONAL\)', param_section.group())
        optional_params.extend(optional_matches)
    
    # Pattern 2: Inline placeholders {param} or [param]
    inline_params = re.findall(r'\{(\w+)\}|\[(\w+)\]', content)
    for match in inline_params:
        param = match[0] or match[1]
        if param not in required_params and param not in optional_params:
            optional_params.append(param)
    
    # Detect tool mode hint from content
    if 'web' in content.lower() or 'http' in content.lower() or 'search' in content.lower():
        tool_mode_hint = "standard"
    if 'research' in content.lower() or 'complex' in content.lower():
        tool_mode_hint = "standard"
        timeout_hint = 2400
    
    return {
        'required_params': required_params,
        'optional_params': optional_params,
        'tool_mode_hint': tool_mode_hint,
        'timeout_hint': timeout_hint
    }


def gather_parameters(required_params: list, optional_params: list, overrides: dict) -> dict:
    """
    Gather parameters from overrides or workspace context.
    For this version, we use only provided overrides.
    """
    gathered = {}
    
    # Use overrides
    for param in required_params + optional_params:
        if param in overrides:
            gathered[param] = overrides[param]
    
    return gathered


def spawn_straf_execution(
    skill_path: str,
    parameters: dict,
    tool_mode: str,
    timeout: int,
    aws_profile: str
) -> dict:
    """
    Spawn STRAF agent execution in background.
    Returns execution tracking info.
    """
    timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    skill_name = Path(skill_path).parent.parent.name
    execution_id = f'{timestamp}-{hash(skill_name) % 10000:04d}'
    
    # Build context string
    context_parts = [f"{k}={v}" for k, v in parameters.items()]
    context_str = ", ".join(context_parts)
    
    # Build command
    command = [
        sys.executable,  # Use same Python interpreter
        str(Path.cwd() / ".olaf/core/agentic/straf/olaf_strands_agent.py"),
        "--prompt", skill_path,
        "--tool-mode", tool_mode,
        "--aws-profile", aws_profile,
        "--timeout", str(timeout)
    ]
    
    # Add context only if not empty
    if context_str:
        command.extend(["--context", context_str])
    
    # Create tracking directory
    tracking_dir = Path.cwd() / ".olaf/work/staging/straf/tracking"
    tracking_dir.mkdir(parents=True, exist_ok=True)
    
    # Create tracking file
    tracking = {
        'skill': skill_name,
        'skill_path': skill_path,
        'execution_id': execution_id,
        'started_at': datetime.now().isoformat(),
        'status': 'spawned',
        'command': ' '.join(command),
        'parameters': parameters,
        'tool_mode': tool_mode,
        'timeout': timeout,
        'aws_profile': aws_profile
    }
    
    tracking_file = tracking_dir / f'execution-{execution_id}.json'
    tracking_file.write_text(json.dumps(tracking, indent=2), encoding='utf-8')
    
    # Spawn process (non-blocking)
    process = subprocess.Popen(
        command,
        cwd=Path.cwd(),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    tracking['pid'] = process.pid
    tracking_file.write_text(json.dumps(tracking, indent=2), encoding='utf-8')
    
    return {
        'execution_id': execution_id,
        'pid': process.pid,
        'tracking_file': str(tracking_file),
        'skill': skill_name,
        'parameters': parameters,
        'tool_mode': tool_mode,
        'timeout': timeout
    }


def main():
    parser = argparse.ArgumentParser(
        description='STRAF Skill Spawner - Autonomous skill execution'
    )
    parser.add_argument(
        '--skill-path',
        required=True,
        help='Path to skill prompt file (e.g., .olaf/core/skills/list-skills/prompts/list-skills.md)'
    )
    parser.add_argument(
        '--context',
        default='',
        help='Context parameters as key=value pairs (comma-separated)'
    )
    parser.add_argument(
        '--tool-mode',
        choices=['minimal', 'standard', 'full'],
        help='Tool mode (auto-detected if not specified)'
    )
    parser.add_argument(
        '--timeout',
        type=int,
        help='Timeout in seconds (auto-detected if not specified)'
    )
    parser.add_argument(
        '--aws-profile',
        default='bedrock',
        help='AWS profile to use (default: bedrock)'
    )
    parser.add_argument(
        '--silent',
        action='store_true',
        help='Suppress output (only return tracking file path)'
    )
    
    args = parser.parse_args()
    
    # Validate skill path
    skill_path = Path(args.skill_path)
    if not skill_path.exists():
        print(f"❌ ERROR: Skill file not found: {skill_path}", file=sys.stderr)
        sys.exit(1)
    
    # Parse context overrides
    context_overrides = {}
    if args.context:
        for pair in args.context.split(','):
            if '=' in pair:
                key, value = pair.strip().split('=', 1)
                context_overrides[key.strip()] = value.strip()
    
    # Analyze skill
    skill_info = extract_parameters_from_skill(skill_path)
    
    # Gather parameters
    parameters = gather_parameters(
        skill_info['required_params'],
        skill_info['optional_params'],
        context_overrides
    )
    
    # Determine tool mode and timeout
    tool_mode = args.tool_mode or skill_info['tool_mode_hint']
    timeout = args.timeout or skill_info['timeout_hint']
    
    # Spawn execution
    execution_info = spawn_straf_execution(
        str(skill_path),
        parameters,
        tool_mode,
        timeout,
        args.aws_profile
    )
    
    if args.silent:
        # Only print tracking file path for programmatic use
        print(execution_info['tracking_file'])
    else:
        # Pretty output for interactive use
        print('🚀 STRAF SKILL SPAWNER - AUTONOMOUS EXECUTION')
        print('=' * 55)
        print(f"Skill: {execution_info['skill']}")
        print(f"Execution ID: {execution_info['execution_id']}")
        print()
        
        if parameters:
            print('Parameters:')
            for key, value in parameters.items():
                print(f'  ✅ {key}: {value}')
        else:
            print('Parameters: None required')
        print()
        
        print('Execution Configuration:')
        print(f"  🛠️  Tool Mode: {execution_info['tool_mode']}")
        print(f"  ⏱️  Timeout: {execution_info['timeout']}s")
        print(f"  ☁️  AWS Profile: {args.aws_profile}")
        print()
        
        print('🔄 Spawned Process:')
        print(f"  PID: {execution_info['pid']}")
        print(f"  Mode: Autonomous (no user interaction)")
        print()
        
        print('📊 Tracking:')
        print(f"  File: {execution_info['tracking_file']}")
        print(f"  Logs: .olaf/work/staging/straf/logs/")
        print()
        
        print('✅ Execution started! Process running in background.')
        print('You can continue working while STRAF completes the task.')
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
