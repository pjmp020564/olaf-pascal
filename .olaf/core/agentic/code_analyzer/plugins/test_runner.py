"""
Test Runner Plugin

Runs unit tests for affected files or generates new tests if missing.
"""

from typing import Dict, Any, List
from pathlib import Path
import subprocess
import json
import re
from plugin_system import Plugin, PluginResult, register_plugin


@register_plugin
class TestRunner(Plugin):
    
    @property
    def name(self) -> str:
        return "test-runner"
    
    @property
    def description(self) -> str:
        return "Runs affected tests or generates missing tests"
    
    def get_required_params(self) -> List[str]:
        return ["affected_files", "project_root"]
    
    def get_optional_params(self) -> Dict[str, Any]:
        return {
            "language": "auto",  # auto-detect or specify: go, python, javascript
            "generate_missing": True,  # Generate tests for files without tests
            "run_tests": True,  # Actually run the tests
            "test_framework": "auto"  # auto-detect or specify test framework
        }
    
    def analyze(self, affected_files: List[str], project_root: str,
                language: str = "auto", generate_missing: bool = True,
                run_tests: bool = True, test_framework: str = "auto") -> PluginResult:
        
        try:
            project_path = Path(project_root)
            
            # Detect language if auto
            if language == "auto":
                language = self._detect_language(affected_files)
            
            # Separate test files from source files
            test_files = []
            source_files = []
            for f in affected_files:
                if self._is_test_file(f, language):
                    test_files.append(f)
                else:
                    source_files.append(f)
            
            # Find or generate tests
            tests_to_run = []
            missing_tests = []
            
            for source_file in source_files:
                test_file = self._find_test_file(source_file, language, project_path)
                if test_file:
                    tests_to_run.append(test_file)
                else:
                    missing_tests.append(source_file)
            
            # Add explicitly affected test files
            tests_to_run.extend(test_files)
            
            # Results container
            results = {
                "language": language,
                "total_affected_files": len(affected_files),
                "source_files": source_files,
                "existing_tests": tests_to_run,
                "missing_tests": missing_tests,
                "test_results": {},
                "generated_tests": []
            }
            
            # Run existing tests
            if run_tests and tests_to_run:
                test_results = self._run_tests(tests_to_run, language, project_path)
                results["test_results"] = test_results
            
            # Generate missing tests
            if generate_missing and missing_tests:
                generated = self._generate_test_stubs(missing_tests, language, project_path)
                results["generated_tests"] = generated
            
            warnings = []
            if missing_tests:
                warnings.append(
                    f"⚠️  {len(missing_tests)} files have no tests. "
                    f"{'Generated stubs.' if generate_missing else 'Consider adding tests.'}"
                )
            
            return PluginResult(
                plugin_name=self.name,
                success=True,
                data=results,
                warnings=warnings
            )
            
        except Exception as e:
            return PluginResult(
                plugin_name=self.name,
                success=False,
                data={},
                errors=[f"Test runner failed: {str(e)}"]
            )
    
    def _detect_language(self, files: List[str]) -> str:
        """Detect programming language from file extensions"""
        extensions = [Path(f).suffix for f in files]
        
        if any(ext in ['.go'] for ext in extensions):
            return 'go'
        elif any(ext in ['.py'] for ext in extensions):
            return 'python'
        elif any(ext in ['.js', '.ts', '.jsx', '.tsx'] for ext in extensions):
            return 'javascript'
        else:
            return 'unknown'
    
    def _is_test_file(self, filepath: str, language: str) -> bool:
        """Check if file is a test file"""
        f = filepath.lower()
        
        patterns = {
            'go': ['_test.go'],
            'python': ['test_', '_test.py', 'test.py'],
            'javascript': ['.test.', '.spec.', '__tests__/']
        }
        
        lang_patterns = patterns.get(language, [])
        return any(pattern in f for pattern in lang_patterns)
    
    def _find_test_file(self, source_file: str, language: str, project_root: Path) -> str:
        """Find corresponding test file for source file"""
        source_path = Path(source_file)
        
        # Language-specific test file patterns
        if language == 'go':
            # Go: accounts.go -> accounts_test.go
            test_path = source_path.with_name(source_path.stem + '_test.go')
        elif language == 'python':
            # Python: accounts.py -> test_accounts.py or accounts_test.py
            test_options = [
                source_path.with_name(f'test_{source_path.name}'),
                source_path.with_name(source_path.stem + '_test.py'),
                source_path.parent / 'tests' / source_path.name
            ]
            for test_path in test_options:
                if (project_root / test_path).exists():
                    return str(test_path)
            return None
        elif language == 'javascript':
            # JS/TS: accounts.js -> accounts.test.js
            test_path = source_path.with_name(
                source_path.stem + '.test' + source_path.suffix
            )
        else:
            return None
        
        # Check if test file exists
        full_path = project_root / test_path
        return str(test_path) if full_path.exists() else None
    
    def _run_tests(self, test_files: List[str], language: str, project_root: Path) -> Dict:
        """Run tests and return results"""
        results = {
            "passed": [],
            "failed": [],
            "errors": []
        }
        
        try:
            if language == 'go':
                # Run go test
                for test_file in test_files:
                    result = subprocess.run(
                        ['go', 'test', '-v', test_file],
                        cwd=project_root,
                        capture_output=True,
                        text=True,
                        timeout=30
                    )
                    if result.returncode == 0:
                        results["passed"].append(test_file)
                    else:
                        results["failed"].append({
                            "file": test_file,
                            "output": result.stdout + result.stderr
                        })
            
            elif language == 'python':
                # Run pytest
                result = subprocess.run(
                    ['python', '-m', 'pytest', '-v'] + test_files,
                    cwd=project_root,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                # Parse pytest output (simplified)
                if result.returncode == 0:
                    results["passed"] = test_files
                else:
                    results["failed"] = [{
                        "files": test_files,
                        "output": result.stdout
                    }]
            
        except subprocess.TimeoutExpired:
            results["errors"].append("Test execution timed out")
        except FileNotFoundError as e:
            results["errors"].append(f"Test runner not found: {e}")
        except Exception as e:
            results["errors"].append(f"Test execution error: {str(e)}")
        
        return results
    
    def _generate_test_stubs(self, source_files: List[str], language: str, project_root: Path) -> List[Dict]:
        """Generate test file stubs for files without tests"""
        generated = []
        
        for source_file in source_files:
            source_path = Path(source_file)
            
            # Determine test file path
            if language == 'go':
                test_path = source_path.with_name(source_path.stem + '_test.go')
                template = self._go_test_template(source_path)
            elif language == 'python':
                test_path = source_path.with_name(f'test_{source_path.name}')
                template = self._python_test_template(source_path)
            elif language == 'javascript':
                test_path = source_path.with_name(
                    source_path.stem + '.test' + source_path.suffix
                )
                template = self._javascript_test_template(source_path)
            else:
                continue
            
            generated.append({
                "source_file": source_file,
                "test_file": str(test_path),
                "template": template,
                "status": "stub_generated"
            })
        
        return generated
    
    def _go_test_template(self, source_path: Path) -> str:
        package_name = source_path.parent.name or "main"
        return f"""package {package_name}

import "testing"

// TODO: Add tests for {source_path.name}

func TestExample(t *testing.T) {{
    // Add your test here
    t.Skip("Not implemented yet")
}}
"""
    
    def _python_test_template(self, source_path: Path) -> str:
        module_name = source_path.stem
        return f"""import pytest
from {module_name} import *

# TODO: Add tests for {source_path.name}

def test_example():
    # Add your test here
    pytest.skip("Not implemented yet")
"""
    
    def _javascript_test_template(self, source_path: Path) -> str:
        return f"""// Tests for {source_path.name}

describe('{source_path.stem}', () => {{
    test.skip('example test', () => {{
        // Add your test here
    }});
}});
"""


if __name__ == "__main__":
    # Example usage
    from plugin_system import registry
    
    affected_files = [
        "handlers/accounts.go",
        "handlers/contexts.go",
        "db/account_helpers.go"
    ]
    
    result = registry.run(
        "test-runner",
        affected_files=affected_files,
        project_root=".",
        run_tests=False,  # Don't actually run (for demo)
        generate_missing=True
    )
    
    print(f"\n✓ Test analysis complete")
    print(f"Existing tests: {len(result.data['existing_tests'])}")
    print(f"Missing tests: {len(result.data['missing_tests'])}")
    
    if result.data['generated_tests']:
        print(f"\nGenerated test stubs:")
        for gen in result.data['generated_tests']:
            print(f"  → {gen['test_file']}")
