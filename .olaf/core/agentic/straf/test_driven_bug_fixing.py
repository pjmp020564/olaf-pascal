#!/usr/bin/env python3
"""
TDD Workflow: Generate Tests → Find Bugs → Fix Source Code

This pipeline:
1. Generates unit tests for source code
2. Runs the tests to find bugs
3. Analyzes failures to identify REAL bugs (not test bugs)
4. Calls STRAF agent to fix the source code
5. Re-runs tests until all pass
"""

import argparse
import subprocess
import sys
from pathlib import Path
import json
import re


def run_test_generation(file_path: str, output_dir: str, aws_profile: str = 'bedrock'):
    """Generate unit tests using STRAF agent"""
    print(f"\n{'='*60}")
    print(f"STEP 1: Generating unit tests for {file_path}")
    print(f"{'='*60}\n")
    
    straf_dir = Path(__file__).parent
    prompt_path = straf_dir / 'prompts' / 'generate-unit-tests-python.md'
    
    # Check if test file already exists
    source_file = Path(file_path)
    expected_test_file = (Path(output_dir) if output_dir else source_file.parent) / f'test_{source_file.stem}.py'
    
    if expected_test_file.exists():
        print(f"📝 Found existing test file: {expected_test_file}")
        print(f"   Agent will AUGMENT existing tests\n")
        context_msg = f'Augment existing tests in {expected_test_file.name} for {file_path}. Add tests for untested functions only.'
    else:
        print(f"📄 Creating new test file: {expected_test_file.name}\n")
        context_msg = f'Generate comprehensive unit tests for {file_path}'
    
    cmd = [
        sys.executable,
        str(straf_dir / 'olaf_strands_agent.py'),
        '--prompt', str(prompt_path),
        '--context', context_msg,
        '--aws-profile', aws_profile,
        '--tool-mode', 'auto',
        '--timeout', '900',
        '--no-confirm'  # Auto-confirm all actions for pipeline use
    ]
    
    if output_dir:
        cmd.extend(['--output-location', output_dir])
    
    print(f"Running: {' '.join(cmd)}\n")
    result = subprocess.run(cmd, capture_output=False, text=True)
    
    return result.returncode == 0


def find_test_file(output_dir: str, source_file: str) -> Path:
    """Find the generated test file"""
    output_path = Path(output_dir) if output_dir else Path.cwd()
    source_name = Path(source_file).stem
    
    test_file = output_path / f'test_{source_name}.py'
    if test_file.exists():
        return test_file
    
    for test_file in output_path.rglob(f'test_{source_name}.py'):
        return test_file
    
    return None


def run_tests(test_file: Path) -> dict:
    """Run tests and capture results"""
    print(f"\n{'='*60}")
    print(f"Running tests: {test_file.name}")
    print(f"{'='*60}\n")
    
    cmd = [sys.executable, '-m', 'pytest', str(test_file), '-v', '--tb=short']
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    print(result.stdout)
    
    # Parse failures
    failures = []
    current_failure = None
    in_failures_section = False
    
    for line in result.stdout.split('\n'):
        # Look for failures section
        if '=== FAILURES ===' in line or '=== short test summary ===' in line:
            in_failures_section = True
            continue
            
        if in_failures_section and 'FAILED' in line and '::' in line:
            # Extract test name - either "FAILED test::name -" or just "FAILED test::name"
            match = re.search(r'FAILED (.*?)(?:\s+-|$)', line)
            if match:
                test_name = match.group(1).strip()
                if current_failure:
                    failures.append(current_failure)
                current_failure = {'test': test_name, 'details': []}
        elif current_failure and (line.startswith('E ') or 'AssertionError' in line):
            current_failure['details'].append(line.strip())
        elif current_failure and (line.startswith('___') or line.startswith('===')):
            # End of this failure section
            failures.append(current_failure)
            current_failure = None
    
    # Append last failure if any
    if current_failure:
        failures.append(current_failure)
    
    return {
        'success': result.returncode == 0,
        'exit_code': result.returncode,
        'output': result.stdout,
        'stderr': result.stderr,
        'failures': failures
    }


def analyze_failures(failures: list, test_file: Path, source_file: Path) -> dict:
    """
    Analyze failures to classify them as test bugs vs source bugs.
    
    CLASSIFICATION HEURISTICS:
    - SOURCE BUG: Test expects exception but code returns value (missing validation)
    - SOURCE BUG: Test expects exception but code doesn't raise it
    - SOURCE BUG: Wrong mathematical/logical result (not precision issues)
    - SOURCE BUG: Code crashes/raises unexpected exceptions
    - TEST BUG: Only precision/formatting/rounding differences
    
    When in doubt, treat as SOURCE BUG - better to check code than assume test is wrong.
    
    Returns:
        dict with 'test_bugs' and 'source_bugs' lists
    """
    print(f"\n{'='*60}")
    print(f"Analyzing {len(failures)} failures...")
    print(f"{'='*60}\n")
    
    test_bugs = []
    source_bugs = []
    
    for failure in failures:
        details_str = ' '.join(failure['details']).lower()
        
        # SOURCE BUG PATTERN 1: Test expects exception but code returns value
        # Example: "Expected ValueError but got 2.0"
        # This means code is silently handling what should be an error
        if 'expected' in details_str and ('error' in details_str or 'exception' in details_str):
            if 'but got' in details_str or 'did not raise' in details_str:
                source_bugs.append(failure)
                print(f"  🐛 Source bug (missing validation): {failure['test']}")
                continue
        
        # SOURCE BUG PATTERN 2: Wrong mathematical/logical result
        # Example: "assert -7.3 == 7.3" (swapped operands)
        if 'assert' in details_str and ('==' in details_str or '!=' in details_str):
            # Check if it's NOT just precision/formatting
            is_precision_issue = any(p in details_str for p in [
                'rounding', 'precision', 'decimal places', 
                '0.0000', 'float representation'
            ])
            if not is_precision_issue:
                source_bugs.append(failure)
                print(f"  🐛 Source bug (wrong logic): {failure['test']}")
                continue
        
        # SOURCE BUG PATTERN 3: Code crashes/raises unexpected exceptions
        if any(err in details_str for err in [
            'traceback', 'attributeerror', 'nameerror', 
            'keyerror', 'indexerror', 'failed'
        ]) and 'expected' not in details_str:
            source_bugs.append(failure)
            print(f"  🐛 Source bug (crash): {failure['test']}")
            continue
        
        # TEST BUG: Only precision/formatting issues
        if any(precision in details_str for precision in [
            'formatting', 'string representation', 'display',
            '3.0', '2.0', '1.0', 'precision mismatch'
        ]) and 'expected' not in details_str:
            test_bugs.append(failure)
            print(f"  📝 Test bug (precision/format): {failure['test']}")
        else:
            # DEFAULT: When in doubt, treat as source bug
            source_bugs.append(failure)
            print(f"  🐛 Source bug (default classification): {failure['test']}")
    
    return {
        'test_bugs': test_bugs,
        'source_bugs': source_bugs
    }


def fix_source_code(source_file: Path, test_file: Path, failures: list, 
                   aws_profile: str) -> bool:
    """
    Call STRAF agent to fix bugs in source code based on test failures.
    
    Args:
        source_file: Path to source file to fix
        test_file: Path to test file
        failures: List of test failures indicating bugs
        aws_profile: AWS profile for agent
    
    Returns:
        True if fixes were applied
    """
    print(f"\n{'='*60}")
    print(f"Fixing source code bugs in {source_file.name}")
    print(f"{'='*60}\n")
    
    if not failures:
        print("No source bugs to fix")
        return False
    
    # Build detailed failure context
    failure_details = []
    for f in failures[:5]:  # Limit to 5 most important
        failure_details.append(f"- {f['test']}")
        for detail in f['details'][:3]:
            failure_details.append(f"  {detail}")
    
    context = f"""
Fix bugs in {source_file.name} identified by failing unit tests.

SOURCE FILE: {source_file.name}
TEST FILE: {test_file.name}

FAILING TESTS (indicating bugs in source code):
{chr(10).join(failure_details)}

INSTRUCTIONS:
1. Read the source file: {source_file.name}
2. Read the test file: {test_file.name}
3. Analyze WHY the tests are failing
4. Identify bugs - INCLUDING hidden bugs (silent data transformations)
5. Fix ONLY the source code to make tests pass
6. DO NOT modify test expectations - tests are correct

The tests define correct behavior. Your job is to make the code match the tests.
"""
    
    straf_dir = Path(__file__).parent
    prompt_path = straf_dir / 'prompts' / 'fix-source-bugs.md'
    
    cmd = [
        sys.executable,
        str(straf_dir / 'olaf_strands_agent.py'),
        '--prompt', str(prompt_path),
        '--context', context,
        '--aws-profile', aws_profile,
        '--tool-mode', 'standard',
        '--timeout', '900',
        '--no-confirm'  # Auto-confirm all actions for pipeline use
    ]
    
    print(f"Calling STRAF agent to fix source code...\n")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(
        description='TDD Pipeline: Generate tests, find bugs, fix source code'
    )
    parser.add_argument('file', help='Source file to test and fix')
    parser.add_argument('--output-dir', help='Directory for test files')
    parser.add_argument('--aws-profile', default='bedrock', help='AWS profile')
    parser.add_argument('--max-iterations', type=int, default=3,
                       help='Max fix iterations (default: 3)')
    parser.add_argument('--skip-test-gen', action='store_true',
                       help='Skip test generation (use existing tests)')
    parser.add_argument('--coverage-threshold', type=float, default=80.0,
                       help='Minimum coverage percentage (default: 80)')
    
    args = parser.parse_args()
    
    source_file = Path(args.file)
    if not source_file.exists():
        print(f"❌ Source file not found: {source_file}")
        sys.exit(1)
    
    print(f"""
╔══════════════════════════════════════════════════════════╗
║        TDD Pipeline: Test → Find Bugs → Fix Code        ║
╚══════════════════════════════════════════════════════════╝

Source File:    {source_file}
Output Dir:     {args.output_dir or 'current directory'}
Max Iterations: {args.max_iterations}
""")
    
    # Step 1: Generate tests
    if not args.skip_test_gen:
        if not run_test_generation(str(source_file), args.output_dir, args.aws_profile):
            print("❌ Test generation failed")
            sys.exit(1)
    
    # Find test file
    test_file = find_test_file(args.output_dir, str(source_file))
    if not test_file:
        print(f"❌ Test file not found")
        sys.exit(1)
    
    print(f"\n✅ Using test file: {test_file}")
    
    # Iterative fix loop
    for iteration in range(1, args.max_iterations + 1):
        print(f"\n{'#'*60}")
        print(f"# ITERATION {iteration}/{args.max_iterations}")
        print(f"{'#'*60}")
        
        # Step 2: Run tests
        results = run_tests(test_file)
        
        if results['success']:
            print(f"\n{'='*60}")
            print(f"✅ SUCCESS: All tests pass!")
            print(f"{'='*60}")
            
            # Run coverage
            coverage_cmd = [
                sys.executable, '-m', 'pytest', str(test_file),
                '--cov=' + str(source_file.parent),
                '--cov-report=term-missing'
            ]
            subprocess.run(coverage_cmd)
            
            print(f"\n📄 Source File: {source_file}")
            print(f"📄 Test File: {test_file}")
            sys.exit(0)
        
        # Step 3: Analyze failures
        classification = analyze_failures(results['failures'], test_file, source_file)
        
        print(f"\n📊 Failure Analysis:")
        print(f"  Test bugs (wrong assertions): {len(classification['test_bugs'])}")
        print(f"  Source bugs (real bugs):      {len(classification['source_bugs'])}")
        
        if not classification['source_bugs']:
            print(f"\n⚠️  All failures are test bugs, not source bugs")
            print(f"💡 Run 'generate_and_validate_tests.py --auto-fix' to fix test assertions")
            sys.exit(1)
        
        # Step 4: Fix source code
        if iteration < args.max_iterations:
            fixed = fix_source_code(
                source_file,
                test_file,
                classification['source_bugs'],
                args.aws_profile
            )
            
            if not fixed:
                print(f"⚠️  Agent couldn't fix bugs in iteration {iteration}")
        else:
            print(f"\n❌ Max iterations reached")
            break
    
    # Final summary
    print(f"\n{'='*60}")
    print(f"❌ FAILED: Some bugs remain after {args.max_iterations} iterations")
    print(f"{'='*60}")
    
    if classification['source_bugs']:
        print(f"\nRemaining bugs ({len(classification['source_bugs'])}):")
        for bug in classification['source_bugs'][:5]:
            print(f"  - {bug['test']}")
    
    print(f"\n💡 Tips:")
    print(f"  - Review the failures above")
    print(f"  - Check if tests are correct")
    print(f"  - Manually fix complex bugs")
    print(f"  - Increase --max-iterations if needed")
    
    sys.exit(1)


if __name__ == '__main__':
    main()
