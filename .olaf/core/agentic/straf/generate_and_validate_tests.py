#!/usr/bin/env python3
"""
Unit Test Generation and Validation Script for OLAF STRAF

This script:
1. Generates unit tests for a Python file using the STRAF agent
2. Validates the generated tests can be executed
3. Runs the tests and reports results
"""

import argparse
import subprocess
import sys
from pathlib import Path
import json


def run_test_generation(file_path: str, output_dir: str, aws_profile: str = 'bedrock'):
    """Run the STRAF agent to generate unit tests"""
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
        print(f"   Agent will AUGMENT existing tests, not replace them\n")
        context_msg = f'Augment existing tests in {expected_test_file.name} for {file_path}. Add tests for untested functions only. Do not duplicate existing tests.'
    else:
        print(f"📄 No existing test file found")
        print(f"   Agent will CREATE new test file: {expected_test_file.name}\n")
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
    
    if result.returncode != 0:
        print(f"\n❌ Test generation failed with exit code {result.returncode}")
        return False
    
    print(f"\n✅ Test generation completed successfully")
    return True


def find_generated_test_file(output_dir: str, source_file: str) -> Path:
    """Find the generated test file"""
    output_path = Path(output_dir) if output_dir else Path.cwd()
    source_name = Path(source_file).stem
    
    # Look for test_<source_name>.py
    test_file = output_path / f'test_{source_name}.py'
    
    if test_file.exists():
        return test_file
    
    # Search recursively
    for test_file in output_path.rglob(f'test_{source_name}.py'):
        return test_file
    
    # Search for any test file created recently
    for test_file in output_path.rglob('test_*.py'):
        return test_file
    
    return None


def validate_test_syntax(test_file: Path) -> bool:
    """Validate that the generated test file has valid Python syntax"""
    print(f"\n{'='*60}")
    print(f"STEP 2: Validating test file syntax")
    print(f"{'='*60}\n")
    
    cmd = [sys.executable, '-m', 'py_compile', str(test_file)]
    
    print(f"Running: {' '.join(cmd)}\n")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ Syntax validation failed:")
        print(result.stderr)
        return False
    
    print(f"✅ Test file has valid Python syntax")
    return True


def fix_failing_tests(test_file: Path, source_file: Path, test_results: dict, 
                     aws_profile: str, max_iterations: int = 2) -> bool:
    """
    Iteratively fix failing tests by calling the agent with failure information.
    
    Args:
        test_file: Path to the test file
        source_file: Path to the source file being tested
        test_results: Results from initial test run
        aws_profile: AWS profile to use
        max_iterations: Maximum number of fix attempts
    
    Returns:
        True if tests pass after fixes, False otherwise
    """
    print(f"\n{'='*60}")
    print(f"STEP 5: Fixing failing tests")
    print(f"{'='*60}\n")
    
    straf_dir = Path(__file__).parent
    
    for iteration in range(1, max_iterations + 1):
        print(f"\n--- Fix Attempt {iteration}/{max_iterations} ---\n")
        
        # Create a detailed context about the failures
        failure_context = f"""
Fix the failing unit tests for {source_file.name}.

FAILED TESTS:
{chr(10).join(test_results['failed_tests'])}

TEST OUTPUT:
{test_results['output'][-2000:]}  

INSTRUCTIONS:
1. Read the test file: {test_file.name}
2. Read the source file: {source_file.name}
3. Analyze the failures - determine if:
   - Test has wrong expectations (fix the test)
   - Source code has a bug (report it - don't fix source)
   - Test has incorrect assertions (fix the test)
4. Update ONLY the test file to fix assertion errors
5. DO NOT modify the source code
6. Ensure tests accurately reflect actual code behavior

Focus on fixing assertion precision, formatting expectations, and test logic errors.
"""
        
        # Call agent to fix the tests
        cmd = [
            sys.executable,
            str(straf_dir / 'olaf_strands_agent.py'),
            '--prompt', str(straf_dir / 'prompts' / 'generate-unit-tests-python.md'),
            '--context', failure_context,
            '--aws-profile', aws_profile,
            '--tool-mode', 'standard',
            '--timeout', '600',
            '--no-confirm'  # Auto-confirm all actions for pipeline use
        ]
        
        print(f"Calling STRAF agent to fix tests...\n")
        result = subprocess.run(cmd, capture_output=False, text=True)  # Show agent output live
        
        if result.returncode != 0:
            print(f"⚠️  Agent failed to fix tests (iteration {iteration})")
            continue
        
        # Re-run tests
        print(f"\nRe-running tests after fix attempt {iteration}...\n")
        new_results = run_tests(test_file, coverage=False)
        
        if new_results['success']:
            print(f"\n✅ Tests fixed successfully after {iteration} iteration(s)!")
            return True
        
        # Update results for next iteration
        test_results = new_results
    
    print(f"\n❌ Failed to fix tests after {max_iterations} iterations")
    return False


def install_test_dependencies() -> bool:
    """Install required testing dependencies"""
    print(f"\n{'='*60}")
    print(f"STEP 3: Installing test dependencies")
    print(f"{'='*60}\n")
    
    dependencies = [
        'pytest',
        'pytest-mock',
        'pytest-cov',
        'pytest-asyncio'
    ]
    
    cmd = [sys.executable, '-m', 'pip', 'install', '--quiet'] + dependencies
    
    print(f"Installing: {', '.join(dependencies)}\n")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"⚠️  Failed to install some dependencies:")
        print(result.stderr)
        return False
    
    print(f"✅ Test dependencies installed")
    return True


def run_tests(test_file: Path, coverage: bool = True) -> dict:
    """Run the generated tests using pytest"""
    print(f"\n{'='*60}")
    print(f"STEP 4: Running generated tests")
    print(f"{'='*60}\n")
    
    cmd = [sys.executable, '-m', 'pytest', str(test_file), '-v']
    
    if coverage:
        # Add coverage reporting
        source_dir = test_file.parent.parent / 'src'
        if not source_dir.exists():
            source_dir = test_file.parent
        
        cmd.extend([
            '--cov=' + str(source_dir),
            '--cov-report=term-missing',
            '--cov-report=json'
        ])
    
    print(f"Running: {' '.join(cmd)}\n")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    print(result.stdout)
    if result.stderr:
        print(result.stderr)
    
    # Parse results
    results = {
        'success': result.returncode == 0,
        'exit_code': result.returncode,
        'output': result.stdout,
        'stderr': result.stderr,
        'failed_tests': []
    }
    
    # Parse failed tests from output
    if not results['success']:
        for line in result.stdout.split('\n'):
            if 'FAILED' in line:
                results['failed_tests'].append(line.strip())
    
    # Try to parse coverage if available
    coverage_file = Path('coverage.json')
    if coverage_file.exists():
        try:
            with open(coverage_file) as f:
                coverage_data = json.load(f)
                results['coverage'] = coverage_data.get('totals', {}).get('percent_covered', 0)
        except Exception as e:
            print(f"⚠️  Could not parse coverage data: {e}")
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description='Generate and validate unit tests for Python files using OLAF STRAF'
    )
    parser.add_argument(
        'file',
        help='Python file to generate tests for'
    )
    parser.add_argument(
        '--output-dir',
        help='Directory to save generated tests (default: current directory)'
    )
    parser.add_argument(
        '--aws-profile',
        default='bedrock',
        help='AWS profile to use (default: bedrock)'
    )
    parser.add_argument(
        '--skip-validation',
        action='store_true',
        help='Skip syntax validation'
    )
    parser.add_argument(
        '--skip-run',
        action='store_true',
        help='Skip running the tests'
    )
    parser.add_argument(
        '--no-coverage',
        action='store_true',
        help='Skip coverage reporting'
    )
    parser.add_argument(
        '--auto-fix',
        action='store_true',
        help='Automatically attempt to fix failing tests'
    )
    parser.add_argument(
        '--max-fix-iterations',
        type=int,
        default=2,
        help='Maximum iterations for auto-fixing tests (default: 2)'
    )
    
    args = parser.parse_args()
    
    # Validate input file exists
    source_file = Path(args.file)
    if not source_file.exists():
        print(f"❌ Error: File not found: {source_file}")
        sys.exit(1)
    
    print(f"""
╔══════════════════════════════════════════════════════════╗
║  OLAF STRAF Unit Test Generation & Validation Pipeline  ║
╚══════════════════════════════════════════════════════════╝

Source File: {source_file}
Output Dir:  {args.output_dir or 'current directory'}
AWS Profile: {args.aws_profile}
""")
    
    # Step 1: Generate tests
    if not run_test_generation(str(source_file), args.output_dir, args.aws_profile):
        print(f"\n❌ FAILED: Test generation failed")
        sys.exit(1)
    
    # Find the generated test file
    test_file = find_generated_test_file(args.output_dir, str(source_file))
    
    if not test_file:
        print(f"\n⚠️  WARNING: Could not find generated test file")
        print(f"Expected: test_{source_file.stem}.py")
        print(f"Searched in: {args.output_dir or 'current directory'}")
        sys.exit(1)
    
    print(f"\n📄 Found generated test file: {test_file}")
    
    # Step 2: Validate syntax
    if not args.skip_validation:
        if not validate_test_syntax(test_file):
            print(f"\n❌ FAILED: Test file has syntax errors")
            sys.exit(1)
    
    # Step 3: Install dependencies
    if not args.skip_run:
        install_test_dependencies()
    
    # Step 4: Run tests
    if not args.skip_run:
        results = run_tests(test_file, coverage=not args.no_coverage)
        
        # Step 5: Auto-fix if requested and tests failed
        if not results['success'] and args.auto_fix:
            print(f"\n⚠️  Tests failed. Attempting automatic fixes...")
            fixed = fix_failing_tests(
                test_file, 
                source_file, 
                results, 
                args.aws_profile,
                args.max_fix_iterations
            )
            
            if fixed:
                # Re-run with coverage if originally requested
                results = run_tests(test_file, coverage=not args.no_coverage)
        
        print(f"\n{'='*60}")
        print(f"SUMMARY")
        print(f"{'='*60}\n")
        
        if results['success']:
            print(f"✅ ALL TESTS PASSED")
            if 'coverage' in results:
                print(f"📊 Code Coverage: {results['coverage']:.1f}%")
        else:
            print(f"❌ SOME TESTS FAILED")
            print(f"Exit Code: {results['exit_code']}")
            if results['failed_tests']:
                print(f"\nFailed tests ({len(results['failed_tests'])}):")
                for failed in results['failed_tests'][:5]:  # Show first 5
                    print(f"  - {failed}")
                if len(results['failed_tests']) > 5:
                    print(f"  ... and {len(results['failed_tests']) - 5} more")
            
            if not args.auto_fix:
                print(f"\n💡 Tip: Use --auto-fix to automatically attempt to fix failing tests")
        
        print(f"\n📄 Test File: {test_file}")
        
        sys.exit(0 if results['success'] else 1)
    
    print(f"\n✅ SUCCESS: Test generation and validation completed")
    print(f"📄 Test File: {test_file}")
    print(f"\nTo run the tests:")
    print(f"  pytest {test_file} -v")


if __name__ == '__main__':
    main()
