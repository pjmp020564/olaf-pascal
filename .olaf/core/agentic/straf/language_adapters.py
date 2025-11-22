"""
Language-specific adapters for test pipeline

Provides abstraction layer for different programming languages,
enabling the test pipeline to work with Python, TypeScript/JavaScript, Go, etc.
"""

import subprocess
import json
import re
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class TestResult:
    """Results from running tests"""
    success: bool
    total_tests: int
    passed: int
    failed: int
    failures: List[Dict]  # List of {test_name, error_message, file, line}
    output: str
    coverage: Optional[float] = None


@dataclass
class CoverageResult:
    """Code coverage results"""
    file: str
    coverage_percent: float
    lines_total: int
    lines_covered: int
    uncovered_lines: List[int]


class LanguageAdapter(ABC):
    """Base class for language-specific adapters"""
    
    def __init__(self, repo_path: Path):
        self.repo_path = repo_path
    
    @abstractmethod
    def get_test_file_pattern(self) -> str:
        """Returns glob pattern for test files"""
        pass
    
    @abstractmethod
    def get_source_file_extensions(self) -> List[str]:
        """Returns list of source file extensions"""
        pass
    
    @abstractmethod
    def run_tests(self, test_file: Optional[str] = None) -> TestResult:
        """Run tests, optionally for a specific file"""
        pass
    
    @abstractmethod
    def get_coverage(self, source_file: str) -> Optional[CoverageResult]:
        """Get coverage for a specific source file"""
        pass
    
    @abstractmethod
    def get_test_file_for_source(self, source_file: str) -> Optional[str]:
        """Find test file corresponding to source file"""
        pass
    
    @abstractmethod
    def get_generate_tests_prompt(self) -> str:
        """Return path to prompt file for test generation"""
        pass
    
    @abstractmethod
    def parse_test_failures(self, output: str) -> List[Dict]:
        """Parse test runner output to extract failures"""
        pass


class TypeScriptAdapter(LanguageAdapter):
    """Adapter for TypeScript/JavaScript projects"""
    
    def __init__(self, repo_path: Path, framework: str = 'jest'):
        super().__init__(repo_path)
        self.framework = framework  # jest, mocha, vitest
        self.package_json = self._load_package_json()
    
    def _load_package_json(self) -> Dict:
        """Load package.json to detect configuration"""
        package_json_path = self.repo_path / 'package.json'
        if package_json_path.exists():
            with open(package_json_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _detect_framework(self) -> str:
        """Auto-detect test framework from package.json"""
        if not self.package_json:
            return 'jest'
        
        deps = {**self.package_json.get('dependencies', {}), 
                **self.package_json.get('devDependencies', {})}
        
        if 'vitest' in deps:
            return 'vitest'
        elif 'mocha' in deps:
            return 'mocha'
        elif '@jest/globals' in deps or 'jest' in deps:
            return 'jest'
        
        return 'jest'
    
    def get_test_file_pattern(self) -> str:
        """Returns glob pattern for test files"""
        # Common patterns: *.test.ts, *.spec.ts, *.test.js, *.spec.js
        return "**/*.{test,spec}.{ts,tsx,js,jsx}"
    
    def get_source_file_extensions(self) -> List[str]:
        return ['.ts', '.tsx', '.js', '.jsx']
    
    def run_tests(self, test_file: Optional[str] = None) -> TestResult:
        """Run tests using npm/yarn test"""
        framework = self._detect_framework()
        
        # Build command
        if test_file:
            if framework == 'jest':
                cmd = ['npm', 'test', '--', test_file, '--verbose']
            elif framework == 'vitest':
                cmd = ['npm', 'run', 'test', '--', test_file]
            else:  # mocha
                cmd = ['npm', 'test', '--', test_file]
        else:
            cmd = ['npm', 'test']
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            output = result.stdout + result.stderr
            failures = self.parse_test_failures(output)
            
            # Parse test counts
            total, passed, failed = self._parse_test_counts(output, framework)
            
            return TestResult(
                success=result.returncode == 0,
                total_tests=total,
                passed=passed,
                failed=failed,
                failures=failures,
                output=output
            )
            
        except subprocess.TimeoutExpired:
            return TestResult(
                success=False,
                total_tests=0,
                passed=0,
                failed=0,
                failures=[],
                output="Test execution timeout"
            )
        except Exception as e:
            return TestResult(
                success=False,
                total_tests=0,
                passed=0,
                failed=0,
                failures=[],
                output=f"Error running tests: {e}"
            )
    
    def _parse_test_counts(self, output: str, framework: str) -> Tuple[int, int, int]:
        """Parse test counts from output"""
        if framework == 'jest':
            # Jest format: "Tests: 2 failed, 10 passed, 12 total"
            match = re.search(r'Tests:\s+(?:(\d+)\s+failed,\s+)?(\d+)\s+passed,\s+(\d+)\s+total', output)
            if match:
                failed = int(match.group(1) or 0)
                passed = int(match.group(2) or 0)
                total = int(match.group(3) or 0)
                return total, passed, failed
        
        elif framework == 'vitest':
            # Vitest format: "Test Files  1 passed (1)"
            # "Tests  10 passed (10)"
            match = re.search(r'Tests\s+(\d+)\s+passed', output)
            if match:
                passed = int(match.group(1))
                return passed, passed, 0
        
        return 0, 0, 0
    
    def get_coverage(self, source_file: str) -> Optional[CoverageResult]:
        """Get coverage using nyc or built-in coverage"""
        try:
            # Run tests with coverage
            cmd = ['npm', 'test', '--', '--coverage', '--json']
            result = subprocess.run(
                cmd,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            # Parse coverage JSON (Jest format)
            # Coverage is usually in coverage/coverage-final.json
            coverage_file = self.repo_path / 'coverage' / 'coverage-final.json'
            if coverage_file.exists():
                with open(coverage_file, 'r') as f:
                    coverage_data = json.load(f)
                
                # Find coverage for specific file
                for file_path, data in coverage_data.items():
                    if source_file in file_path:
                        statements = data.get('s', {})
                        total = len(statements)
                        covered = sum(1 for v in statements.values() if v > 0)
                        percent = (covered / total * 100) if total > 0 else 0
                        
                        # Get uncovered lines
                        uncovered = [
                            int(line) for line, count in statements.items() 
                            if count == 0
                        ]
                        
                        return CoverageResult(
                            file=source_file,
                            coverage_percent=round(percent, 2),
                            lines_total=total,
                            lines_covered=covered,
                            uncovered_lines=uncovered
                        )
            
            return None
            
        except Exception as e:
            print(f"Coverage analysis failed: {e}")
            return None
    
    def get_test_file_for_source(self, source_file: str) -> Optional[str]:
        """Find test file for source file"""
        source_path = Path(source_file)
        base_name = source_path.stem
        parent = source_path.parent
        
        # Common patterns
        patterns = [
            f"{base_name}.test.{source_path.suffix[1:]}",
            f"{base_name}.spec.{source_path.suffix[1:]}",
            f"__tests__/{base_name}.test.{source_path.suffix[1:]}",
            f"__tests__/{base_name}.spec.{source_path.suffix[1:]}",
        ]
        
        for pattern in patterns:
            test_file = parent / pattern
            if test_file.exists():
                return str(test_file)
        
        return None
    
    def get_generate_tests_prompt(self) -> str:
        """Return path to TypeScript test generation prompt"""
        return "prompts/generate-unit-tests-typescript.md"
    
    def parse_test_failures(self, output: str) -> List[Dict]:
        """Parse Jest/Vitest test failures"""
        failures = []
        
        # Jest format:
        # ● TestSuite › test name
        #   Error message
        #   at file.ts:line:col
        
        current_test = None
        current_error = []
        
        for line in output.split('\n'):
            # Test name
            if line.strip().startswith('●'):
                if current_test and current_error:
                    failures.append({
                        'test_name': current_test,
                        'error_message': '\n'.join(current_error),
                        'file': '',
                        'line': 0
                    })
                current_test = line.strip('● ').strip()
                current_error = []
            
            # Error line
            elif current_test and line.strip():
                current_error.append(line.strip())
                
                # Extract file and line from stack trace
                match = re.search(r'at\s+.*?\((.+?):(\d+):(\d+)\)', line)
                if match and failures:
                    failures[-1]['file'] = match.group(1)
                    failures[-1]['line'] = int(match.group(2))
        
        # Add last failure
        if current_test and current_error:
            failures.append({
                'test_name': current_test,
                'error_message': '\n'.join(current_error),
                'file': '',
                'line': 0
            })
        
        return failures


class JavaScriptAdapter(TypeScriptAdapter):
    """Adapter for JavaScript projects (inherits from TypeScript)"""
    
    def get_source_file_extensions(self) -> List[str]:
        return ['.js', '.jsx']
    
    def get_generate_tests_prompt(self) -> str:
        return "prompts/generate-unit-tests-javascript.md"


def detect_language(repo_path: Path) -> Optional[LanguageAdapter]:
    """Auto-detect language and return appropriate adapter"""
    
    # Check for package.json (TypeScript/JavaScript)
    if (repo_path / 'package.json').exists():
        # Check for TypeScript
        if (repo_path / 'tsconfig.json').exists():
            return TypeScriptAdapter(repo_path)
        
        # Check for .ts files
        ts_files = list(repo_path.glob('**/*.ts'))
        if ts_files:
            return TypeScriptAdapter(repo_path)
        
        # Default to JavaScript
        return JavaScriptAdapter(repo_path)
    
    # Check for Python (setup.py, pyproject.toml, *.py)
    if ((repo_path / 'setup.py').exists() or 
        (repo_path / 'pyproject.toml').exists() or
        list(repo_path.glob('**/*.py'))):
        # Import Python adapter (not implemented here yet)
        return None  # Would return PythonAdapter(repo_path)
    
    # Check for Go (go.mod)
    if (repo_path / 'go.mod').exists():
        # Would return GoAdapter(repo_path)
        return None
    
    return None
