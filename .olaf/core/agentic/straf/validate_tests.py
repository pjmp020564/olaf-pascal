#!/usr/bin/env python3
"""
Test Validation Pipeline: Check for Conflicting or Invalid Tests

This pipeline runs BEFORE test augmentation to ensure existing tests are valid:
1. Runs existing tests
2. Static scan: Detects obvious conflicts (fast, no agent)
3. Deep scan (optional): Agent detects subtle semantic conflicts
4. Generates action file for automated test cleanup

Run this before generate_and_validate_tests.py or tdd_fix_source_bugs.py
"""

import argparse
import subprocess
import sys
from pathlib import Path
import re
from collections import defaultdict
import json
from datetime import datetime


def find_test_file(source_file: Path) -> Path:
    """Find the test file for a source file"""
    source_name = source_file.stem
    
    # Check same directory
    test_file = source_file.parent / f'test_{source_name}.py'
    if test_file.exists():
        return test_file
    
    # Check tests/ subdirectory
    tests_dir = source_file.parent / 'tests'
    if tests_dir.exists():
        test_file = tests_dir / f'test_{source_name}.py'
        if test_file.exists():
            return test_file
    
    return None


def run_tests(test_file: Path) -> dict:
    """Run tests and capture results"""
    print(f"\n{'='*60}")
    print(f"Running existing tests: {test_file.name}")
    print(f"{'='*60}\n")
    
    cmd = [sys.executable, '-m', 'pytest', str(test_file), '-v', '--tb=short']
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    print(result.stdout)
    
    return {
        'success': result.returncode == 0,
        'output': result.stdout,
        'stderr': result.stderr
    }


def analyze_test_conflicts(test_file: Path) -> dict:
    """
    Analyze test file for potential conflicts.
    
    Conflicts to detect:
    1. Multiple tests for same function with different expectations
    2. Tests documenting bugs vs tests expecting correct behavior
    3. Tests with names like *_bug that might conflict with *_should_fail
    """
    print(f"\n{'='*60}")
    print(f"Analyzing test file for conflicts")
    print(f"{'='*60}\n")
    
    with open(test_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find all test methods
    test_pattern = r'def (test_\w+)\(self\):'
    tests = re.findall(test_pattern, content)
    
    # Group tests by what they're testing
    test_groups = defaultdict(list)
    for test_name in tests:
        # Extract base name (without _bug, _should_fail, etc suffixes)
        base_name = re.sub(r'_(bug|should_fail|expected|actual|works|fails)$', '', test_name)
        test_groups[base_name].append(test_name)
    
    # Find potential conflicts
    conflicts = []
    bug_documentation_tests = []
    
    for base_name, related_tests in test_groups.items():
        if len(related_tests) > 1:
            # Check for _bug vs _should_fail pattern
            has_bug = any('_bug' in t for t in related_tests)
            has_should_fail = any('should_fail' in t for t in related_tests)
            
            if has_bug and has_should_fail:
                conflicts.append({
                    'type': 'conflicting_expectations',
                    'base': base_name,
                    'tests': related_tests,
                    'description': f"Tests for '{base_name}' have conflicting expectations"
                })
                
                # Mark _bug tests as documentation that should be removed
                for test in related_tests:
                    if '_bug' in test:
                        bug_documentation_tests.append(test)
    
    # Also find standalone bug documentation tests
    for test in tests:
        if '_bug' in test and test not in bug_documentation_tests:
            # Check test content for bug documentation patterns
            test_start = content.find(f'def {test}(')
            if test_start != -1:
                # Get next ~20 lines
                test_section = content[test_start:test_start+1000]
                if any(pattern in test_section.lower() for pattern in [
                    'documents the bug',
                    'exposes the bug',
                    'bug still exists',
                    'when bug is fixed'
                ]):
                    bug_documentation_tests.append(test)
    
    return {
        'total_tests': len(tests),
        'conflicts': conflicts,
        'bug_documentation_tests': bug_documentation_tests,
        'has_issues': len(conflicts) > 0 or len(bug_documentation_tests) > 0
    }


def report_findings(analysis: dict, test_results: dict):
    """Print analysis report and return action items"""
    print(f"\n{'='*60}")
    print(f"TEST VALIDATION REPORT (Static Scan)")
    print(f"{'='*60}\n")
    
    print(f"Total tests found: {analysis['total_tests']}")
    print(f"Test execution: {'✅ PASSED' if test_results['success'] else '❌ FAILED'}\n")
    
    action_items = []
    
    if analysis['conflicts']:
        print(f"⚠️  Found {len(analysis['conflicts'])} CONFLICTING TEST GROUP(S):\n")
        for i, conflict in enumerate(analysis['conflicts'], 1):
            print(f"{i}. {conflict['description']}")
            print(f"   Base: {conflict['base']}")
            print(f"   Tests: {', '.join(conflict['tests'])}\n")
            
            # Generate action items for conflicts
            for test in conflict['tests']:
                if '_bug' in test:
                    action_items.append({
                        'source': 'static_scan',
                        'issue_type': 'conflicting_expectations',
                        'severity': 'major',
                        'tests_involved': conflict['tests'],
                        'recommendation': 'remove_test',
                        'details': {
                            'test_to_remove': test,
                            'reasoning': 'Bug documentation test conflicts with correct behavior test'
                        }
                    })
    
    if analysis['bug_documentation_tests']:
        print(f"📝 Found {len(analysis['bug_documentation_tests'])} BUG DOCUMENTATION TEST(S):\n")
        for test in analysis['bug_documentation_tests']:
            print(f"   - {test}")
            if test not in [a['details']['test_to_remove'] for a in action_items if 'test_to_remove' in a['details']]:
                action_items.append({
                    'source': 'static_scan',
                    'issue_type': 'bug_documentation',
                    'severity': 'minor',
                    'tests_involved': [test],
                    'recommendation': 'remove_test',
                    'details': {
                        'test_to_remove': test,
                        'reasoning': 'Test documents buggy behavior, should be removed if bug is fixed'
                    }
                })
        print()
        print("   These tests document buggy behavior and should likely be removed")
        print("   once the corresponding *_should_fail tests pass.\n")
    
    return action_items, analysis['has_issues']


def run_deep_scan(source_file: Path, test_file: Path, aws_profile: str) -> list:
    """
    Run agent-based deep scan for subtle semantic conflicts.
    
    Returns list of action items from agent analysis.
    """
    print(f"\n{'='*60}")
    print(f"DEEP SCAN: Agent Analysis (Semantic Conflicts)")
    print(f"{'='*60}\n")
    
    straf_dir = Path(__file__).parent
    prompt_path = straf_dir / 'prompts' / 'detect-test-conflicts.md'
    
    context = f"""
Analyze test file for SUBTLE conflicts that pattern matching cannot detect.

SOURCE FILE: {source_file.name}
TEST FILE: {test_file.name}

INSTRUCTIONS:
1. Read the source file: {source_file.name}
2. Read the test file: {test_file.name}
3. Apply detection patterns from test-conflict-detection-examples.md
4. Generate action items in JSON format

Focus on:
- Semantic conflicts (different names, same behavior, different expectations)
- Wrong expected behavior (test assertions contradict source code)
- Conflicting assertions within same test
- Incomplete error handling tests
- Bug documentation vs correct behavior conflicts

Output JSON array of action items.
"""
    
    cmd = [
        sys.executable,
        str(straf_dir / 'olaf_strands_agent.py'),
        '--prompt', str(prompt_path),
        '--context', context,
        '--aws-profile', aws_profile,
        '--tool-mode', 'auto',
        '--timeout', '600',
        '--no-confirm'
    ]
    
    print(f"Calling STRAF agent for semantic analysis...\n")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"⚠️  Agent scan failed or incomplete\n")
        return []
    
    # Parse agent output for action items (would need to extract JSON from output)
    # For now, return empty list - agent will create outcome files
    print(f"✅ Agent scan complete - check outcome files for detailed analysis\n")
    return []


def save_action_file(action_items: list, test_file: Path, output_dir: Path = None):
    """Save action items to JSON file for non-agentic executor"""
    if not action_items:
        return None
    
    output_dir = output_dir or test_file.parent
    timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    action_file = output_dir / f'{test_file.stem}-cleanup-actions-{timestamp}.json'
    
    action_data = {
        'test_file': str(test_file),
        'generated_at': timestamp,
        'total_actions': len(action_items),
        'actions': action_items
    }
    
    with open(action_file, 'w', encoding='utf-8') as f:
        json.dump(action_data, f, indent=2)
    
    print(f"\n{'='*60}")
    print(f"📄 Action file saved: {action_file.name}")
    print(f"{'='*60}\n")
    print(f"Actions to apply: {len(action_items)}")
    print(f"\nTo clean tests, run:")
    print(f"  python cleanup_tests.py {action_file}\n")
    
    return action_file


def main():
    parser = argparse.ArgumentParser(
        description='Validate existing tests for conflicts before augmentation'
    )
    parser.add_argument('file', help='Source file to check tests for')
    parser.add_argument('--deep-scan', action='store_true',
                       help='Run agent-based semantic conflict detection (slower but thorough)')
    parser.add_argument('--aws-profile', default='bedrock',
                       help='AWS profile for deep scan agent')
    parser.add_argument('--output-dir', type=Path,
                       help='Directory to save action file')
    
    args = parser.parse_args()
    
    source_file = Path(args.file)
    if not source_file.exists():
        print(f"Error: Source file not found: {source_file}")
        return 1
    
    test_file = find_test_file(source_file)
    if not test_file:
        print(f"No test file found for {source_file.name}")
        print(f"✅ Safe to generate new tests")
        return 0
    
    print(f"╔══════════════════════════════════════════════════════════╗")
    print(f"║           Test Validation Pipeline                      ║")
    print(f"╚══════════════════════════════════════════════════════════╝\n")
    print(f"Source File: {source_file.name}")
    print(f"Test File:   {test_file.name}")
    if args.deep_scan:
        print(f"Mode:        Static + Deep Scan (Agent)\n")
    else:
        print(f"Mode:        Static Scan Only\n")
    
    # Run tests
    test_results = run_tests(test_file)
    
    # Static analysis
    analysis = analyze_test_conflicts(test_file)
    
    # Report findings and collect action items
    action_items, has_issues = report_findings(analysis, test_results)
    
    # Deep scan if requested
    if args.deep_scan:
        agent_actions = run_deep_scan(source_file, test_file, args.aws_profile)
        action_items.extend(agent_actions)
    
    # Save action file if issues found
    if action_items:
        save_action_file(action_items, test_file, args.output_dir)
        
        print(f"{'='*60}")
        print(f"⚠️  RECOMMENDATION")
        print(f"{'='*60}\n")
        print("Before augmenting tests or running TDD pipeline:")
        print()
        print("1. Review the action file")
        print("2. Run cleanup_tests.py to apply fixes")
        print("3. Re-run this validation to ensure no conflicts remain\n")
        return 1
    else:
        print(f"✅ No conflicts detected - safe to proceed with test augmentation\n")
        return 0


if __name__ == '__main__':
    sys.exit(main())
