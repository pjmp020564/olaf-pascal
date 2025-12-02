#!/usr/bin/env python3
"""
Universal Test Runner - Step 8

Runs tests for refactored code in any language.
Detects language from step3 structure and runs appropriate test commands.
If tests fail, uses LLM to fix the tests (not the source code).
"""

import json
import subprocess
import sys
from pathlib import Path
from test_fixer import fix_failing_tests


class TestRunner:
    """Language-agnostic test runner."""
    
    def __init__(self, language, source_dir):
        self.language = language.lower()
        self.source_dir = Path(source_dir)
        # For certain languages, we need to find the project root
        self.test_dir = self._find_project_root()
    
    def _find_project_root(self):
        """Find the project root directory based on language-specific markers."""
        current_dir = self.source_dir
        
        # Project root markers by language
        markers = {
            'typescript': ['package.json', 'tsconfig.json'],
            'javascript': ['package.json'],
            'java': ['pom.xml', 'build.gradle', 'build.gradle.kts'],
            'python': ['setup.py', 'pyproject.toml', 'requirements.txt', 'pytest.ini'],
            'rust': ['Cargo.toml'],
            'csharp': ['*.csproj', '*.sln'],
            'go': ['go.mod'],
        }
        
        lang_markers = markers.get(self.language, [])
        
        # Walk up the directory tree looking for project markers
        for _ in range(10):  # Limit search depth
            if not current_dir or current_dir == current_dir.parent:
                break
            
            # Check for any marker file
            for marker in lang_markers:
                if '*' in marker:
                    # Glob pattern
                    if list(current_dir.glob(marker)):
                        return current_dir
                else:
                    # Exact file name
                    if (current_dir / marker).exists():
                        return current_dir
            
            current_dir = current_dir.parent
        
        # If no project root found, use source directory
        return self.source_dir
        
    def detect_test_command(self):
        """Detect the appropriate test command for the language."""
        commands = {
            'go': {
                'cmd': ['go', 'test', '-v', './...'],
                'name': 'Go Test',
                'pattern': '*_test.go'
            },
            'python': {
                'cmd': ['python', '-m', 'pytest', '-v'],
                'name': 'Pytest',
                'pattern': 'test_*.py'
            },
            'java': {
                'cmd': ['mvn', 'test'],
                'name': 'Maven Test',
                'pattern': '*Test.java',
                'alt_cmd': ['gradle', 'test']
            },
            'javascript': {
                'cmd': ['npm', 'test'],
                'name': 'NPM Test',
                'pattern': '*.test.js',
                'alt_cmd': ['yarn', 'test']
            },
            'typescript': {
                'cmd': ['npm', 'test'],
                'name': 'NPM Test',
                'pattern': '*.test.ts',
                'alt_cmd': ['yarn', 'test']
            },
            'rust': {
                'cmd': ['cargo', 'test'],
                'name': 'Cargo Test',
                'pattern': '*_test.rs'
            },
            'csharp': {
                'cmd': ['dotnet', 'test'],
                'name': 'Dotnet Test',
                'pattern': '*Test.cs'
            },
            'ruby': {
                'cmd': ['bundle', 'exec', 'rspec'],
                'name': 'RSpec',
                'pattern': '*_spec.rb'
            },
            'php': {
                'cmd': ['./vendor/bin/phpunit'],
                'name': 'PHPUnit',
                'pattern': '*Test.php'
            }
        }
        
        return commands.get(self.language, {
            'cmd': ['echo', f'No test command configured for {self.language}'],
            'name': 'Unknown',
            'pattern': '*_test.*'
        })
    
    def find_test_files(self, pattern):
        """Find all test files matching the pattern, excluding node_modules and vendor dirs."""
        test_files = []
        
        # Directories to exclude from test search
        exclude_dirs = {'node_modules', 'vendor', '.git', '__pycache__', 'venv', 'env', 'target', 'build', 'dist'}
        
        # Search for test files
        for file in self.test_dir.glob(f'**/{pattern}'):
            # Check if any excluded directory is in the path
            if not any(excluded in file.parts for excluded in exclude_dirs):
                test_files.append(file)
        
        return sorted(set(test_files))
    
    def run_tests(self):
        """Run tests and return results."""
        test_config = self.detect_test_command()
        
        print(f"\n{'='*80}")
        print(f"Running {test_config['name']} Tests")
        print(f"Language: {self.language}")
        print(f"Test Directory: {self.test_dir}")
        print(f"{'='*80}\n")
        
        # Find test files
        test_files = self.find_test_files(test_config['pattern'])
        
        if not test_files:
            print(f"⚠️  No test files found matching pattern: {test_config['pattern']}")
            return {
                'success': False,
                'output': '',
                'error': 'No test files found',
                'test_count': 0,
                'passed': 0,
                'failed': 0
            }
        
        print(f"Found {len(test_files)} test file(s):")
        for f in test_files[:10]:  # Show first 10
            print(f"  - {f.relative_to(self.source_dir) if f.is_relative_to(self.source_dir) else f.name}")
        if len(test_files) > 10:
            print(f"  ... and {len(test_files) - 10} more")
        
        print(f"\n{'='*80}")
        print(f"Executing: {' '.join(test_config['cmd'])}")
        print(f"{'='*80}\n")
        
        # Try main command
        result = self._run_command(test_config['cmd'])
        
        # If main command fails and there's an alternative, try it
        if result['returncode'] != 0 and 'alt_cmd' in test_config:
            print(f"\n⚠️  Main command failed, trying alternative: {' '.join(test_config['alt_cmd'])}")
            result = self._run_command(test_config['alt_cmd'])
        
        # Parse results
        return self._parse_results(result, test_config)
    
    def _run_command(self, cmd):
        """Run a command and capture output."""
        try:
            result = subprocess.run(
                cmd,
                cwd=self.test_dir,  # Use project root, not source dir
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            return {
                'returncode': result.returncode,
                'stdout': result.stdout,
                'stderr': result.stderr
            }
        except subprocess.TimeoutExpired:
            return {
                'returncode': -1,
                'stdout': '',
                'stderr': 'Test execution timed out (5 minutes)'
            }
        except FileNotFoundError:
            return {
                'returncode': -1,
                'stdout': '',
                'stderr': f'Command not found: {cmd[0]}'
            }
        except Exception as e:
            return {
                'returncode': -1,
                'stdout': '',
                'stderr': str(e)
            }
    
    def _parse_results(self, result, test_config):
        """Parse test results based on language."""
        output = result['stdout'] + result['stderr']
        
        # Print output
        print(output)
        
        # Language-specific parsing
        parsed = {
            'success': result['returncode'] == 0,
            'output': output,
            'error': result['stderr'] if result['returncode'] != 0 else '',
            'test_count': 0,
            'passed': 0,
            'failed': 0
        }
        
        # Parse Go test output
        if self.language == 'go':
            parsed.update(self._parse_go_results(output))
        
        # Parse Python pytest output
        elif self.language == 'python':
            parsed.update(self._parse_pytest_results(output))
        
        # Parse Java/Maven output
        elif self.language == 'java':
            parsed.update(self._parse_maven_results(output))
        
        # Parse JavaScript/TypeScript npm/jest output
        elif self.language in ['javascript', 'typescript']:
            parsed.update(self._parse_jest_results(output))
        
        # Add more parsers as needed
        
        return parsed
    
    def _parse_go_results(self, output):
        """Parse Go test output."""
        results = {'test_count': 0, 'passed': 0, 'failed': 0}
        
        for line in output.split('\n'):
            if line.startswith('PASS'):
                results['passed'] += 1
            elif line.startswith('FAIL'):
                results['failed'] += 1
            elif '--- PASS:' in line or '--- FAIL:' in line:
                results['test_count'] += 1
        
        return results
    
    def _parse_pytest_results(self, output):
        """Parse pytest output."""
        results = {'test_count': 0, 'passed': 0, 'failed': 0}
        
        # Look for summary line like "5 passed, 2 failed in 1.23s"
        for line in output.split('\n'):
            if 'passed' in line or 'failed' in line:
                if 'passed' in line:
                    try:
                        parts = line.split('passed')
                        num = int(parts[0].strip().split()[-1])
                        results['passed'] = num
                    except:
                        pass
                if 'failed' in line:
                    try:
                        parts = line.split('failed')
                        num = int(parts[0].strip().split()[-1])
                        results['failed'] = num
                    except:
                        pass
        
        results['test_count'] = results['passed'] + results['failed']
        return results
    
    def _parse_maven_results(self, output):
        """Parse Maven test output."""
        results = {'test_count': 0, 'passed': 0, 'failed': 0}
        
        for line in output.split('\n'):
            if 'Tests run:' in line:
                try:
                    # Pattern: "Tests run: 5, Failures: 0, Errors: 0, Skipped: 0"
                    parts = line.split(',')
                    for part in parts:
                        if 'Tests run:' in part:
                            results['test_count'] = int(part.split(':')[1].strip())
                        elif 'Failures:' in part:
                            results['failed'] += int(part.split(':')[1].strip())
                        elif 'Errors:' in part:
                            results['failed'] += int(part.split(':')[1].strip())
                    results['passed'] = results['test_count'] - results['failed']
                except:
                    pass
        
        return results
    
    def _parse_jest_results(self, output):
        """Parse Jest/npm test output for JavaScript/TypeScript."""
        results = {'test_count': 0, 'passed': 0, 'failed': 0}
        
        for line in output.split('\n'):
            # Jest summary line: "Tests:       5 passed, 5 total"
            # or "Tests:       2 failed, 3 passed, 5 total"
            if 'Tests:' in line and ('passed' in line or 'failed' in line):
                try:
                    if 'passed' in line:
                        # Extract passed count
                        parts = line.split('passed')[0].split()
                        results['passed'] = int(parts[-1])
                    if 'failed' in line:
                        # Extract failed count
                        parts = line.split('failed')[0].split()
                        results['failed'] = int(parts[-1])
                    if 'total' in line:
                        # Extract total
                        parts = line.split('total')[0].split()
                        results['test_count'] = int(parts[-1])
                except (ValueError, IndexError):
                    pass
            
            # Alternative format: "Test Suites: 1 failed, 4 passed, 5 total"
            elif 'Test Suites:' in line:
                try:
                    if 'passed' in line:
                        parts = line.split('passed')[0].split()
                        results['passed'] = int(parts[-1])
                    if 'failed' in line:
                        parts = line.split('failed')[0].split()
                        results['failed'] = int(parts[-1])
                except (ValueError, IndexError):
                    pass
        
        # If we got passed/failed but not total, calculate it
        if results['test_count'] == 0 and (results['passed'] > 0 or results['failed'] > 0):
            results['test_count'] = results['passed'] + results['failed']
        
        return results


def main():
    """Main entry point."""
    script_dir = Path(__file__).parent
    structure_file = script_dir / "refactoring_output" / "step3_code_structure.json"
    
    if not structure_file.exists():
        print(f"Error: {structure_file} does not exist")
        print("Please run steps 1-3 first")
        sys.exit(1)
    
    with open(structure_file, 'r') as f:
        structure = json.load(f)
    
    language = structure.get('language', 'unknown')
    source_file = Path(structure['file'])
    source_dir = source_file.parent
    
    print(f"\n{'='*80}")
    print(f"STEP 8: TEST VALIDATION")
    print(f"{'='*80}\n")
    
    # Run tests
    runner = TestRunner(language, source_dir)
    results = runner.run_tests()
    
    # Print summary
    print(f"\n{'='*80}")
    print(f"TEST RESULTS SUMMARY")
    print(f"{'='*80}")
    print(f"Total Tests: {results['test_count']}")
    print(f"Passed: {results['passed']} ✅")
    print(f"Failed: {results['failed']} ❌")
    print(f"Success: {results['success']}")
    print(f"{'='*80}\n")
    
    if results['success']:
        print("🎉 All tests passed!")
        sys.exit(0)
    else:
        # Tests failed - try to fix them using LLM
        print("⚠️  Some tests failed. Attempting to fix tests using LLM...")
        print("Note: We will fix the TEST code, not the source code\n")
        
        # Create a function that re-runs tests
        def rerun_tests():
            return runner.run_tests()
        
        # Try to fix the failing tests
        fixed = fix_failing_tests(
            test_dir=source_dir,
            language=language,
            test_output=results.get('output', results.get('error', '')),
            test_runner_func=rerun_tests,
            max_iterations=3
        )
        
        if fixed:
            print("\n🎉 Tests fixed and now passing!")
            sys.exit(0)
        else:
            print("\n❌ Could not fix all test failures")
            print("Manual intervention may be required")
            sys.exit(1)


if __name__ == "__main__":
    main()
