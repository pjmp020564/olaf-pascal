#!/usr/bin/env python3
"""
Test Inventory Cataloger for Project Onboarding

Finds test files and detects testing frameworks to understand
test coverage and quality assurance practices.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Set


class TestInventory:
    """Catalogs test files and detects testing frameworks."""
    
    # Test directory patterns
    TEST_DIR_PATTERNS = [
        "test", "tests", "__tests__", "spec", "specs",
        "*/test", "*/tests", "*/__tests__", "*/spec"
    ]
    
    # Test file patterns by language
    TEST_FILE_PATTERNS = {
        "python": ["test_*.py", "*_test.py", "tests.py"],
        "javascript": ["*.test.js", "*.spec.js"],
        "typescript": ["*.test.ts", "*.spec.ts", "*.test.tsx", "*.spec.tsx"],
        "java": ["*Test.java", "*Tests.java"],
        "csharp": ["*Test.cs", "*Tests.cs"],
        "go": ["*_test.go"],
        "ruby": ["*_spec.rb", "*_test.rb"],
        "php": ["*Test.php"],
    }
    
    # Framework detection patterns
    FRAMEWORK_INDICATORS = {
        "pytest": ["pytest.ini", "conftest.py", "setup.cfg"],
        "unittest": ["test*.py"],  # Standard library, look for imports
        "jest": ["jest.config.js", "jest.config.ts", "package.json"],
        "mocha": ["mocha.opts", ".mocharc.js", "package.json"],
        "jasmine": ["jasmine.json", "spec/support/jasmine.json"],
        "junit": ["pom.xml", "build.gradle"],
        "nunit": ["*.csproj"],
        "xunit": ["*.csproj"],
        "rspec": [".rspec", "spec/spec_helper.rb"],
        "phpunit": ["phpunit.xml", "phpunit.xml.dist"],
        "gotest": ["go.mod"],
        "vitest": ["vitest.config.ts", "vitest.config.js"],
    }
    
    def __init__(self, repo_path: str):
        """Initialize inventory cataloger with repository path."""
        self.repo = Path(repo_path)
        if not self.repo.exists():
            raise FileNotFoundError(f"Repository path not found: {repo_path}")
    
    def catalog_all(self) -> Dict:
        """Catalog all test files and detect frameworks."""
        test_files = self._find_test_files()
        frameworks = self._detect_frameworks()
        
        return {
            "test_files": test_files,
            "test_frameworks": list(frameworks)
        }
    
    def _find_test_files(self) -> List[Dict]:
        """Find all test files in the repository."""
        test_files = []
        seen_paths = set()
        
        # Search in test directories
        for dir_pattern in self.TEST_DIR_PATTERNS:
            if "*" in dir_pattern:
                matches = list(self.repo.glob(dir_pattern))
            else:
                matches = [self.repo / dir_pattern] if (self.repo / dir_pattern).exists() else []
            
            for test_dir in matches:
                if test_dir.is_dir():
                    # Find all potential test files in this directory
                    for file_path in test_dir.rglob("*"):
                        if file_path.is_file() and file_path not in seen_paths:
                            framework = self._guess_framework_from_file(file_path)
                            module = self._determine_module(file_path)
                            
                            test_files.append({
                                "path": str(file_path.relative_to(self.repo)),
                                "framework": framework,
                                "module": module
                            })
                            seen_paths.add(file_path)
        
        # Search by file patterns
        for lang, patterns in self.TEST_FILE_PATTERNS.items():
            for pattern in patterns:
                for file_path in self.repo.rglob(pattern):
                    if file_path.is_file() and file_path not in seen_paths:
                        framework = self._guess_framework_from_file(file_path)
                        module = self._determine_module(file_path)
                        
                        test_files.append({
                            "path": str(file_path.relative_to(self.repo)),
                            "framework": framework,
                            "module": module
                        })
                        seen_paths.add(file_path)
        
        return test_files
    
    def _detect_frameworks(self) -> Set[str]:
        """Detect testing frameworks used in the repository."""
        frameworks = set()
        
        for framework, indicators in self.FRAMEWORK_INDICATORS.items():
            for indicator in indicators:
                if "*" in indicator:
                    matches = list(self.repo.glob(indicator))
                else:
                    matches = [self.repo / indicator] if (self.repo / indicator).exists() else []
                
                if matches:
                    frameworks.add(framework)
                    break
        
        return frameworks
    
    def _guess_framework_from_file(self, file_path: Path) -> str:
        """Guess the testing framework from file extension and location."""
        suffix = file_path.suffix.lower()
        name = file_path.name.lower()
        
        # Python
        if suffix == ".py":
            if "conftest" in name or any(p.name == "conftest.py" for p in file_path.parents if p.is_relative_to(self.repo)):
                return "pytest"
            return "pytest/unittest"
        
        # JavaScript/TypeScript
        if suffix in [".js", ".ts", ".jsx", ".tsx"]:
            if ".test." in name or ".spec." in name:
                # Check for jest/vitest indicators
                if (self.repo / "jest.config.js").exists() or (self.repo / "jest.config.ts").exists():
                    return "jest"
                if (self.repo / "vitest.config.js").exists() or (self.repo / "vitest.config.ts").exists():
                    return "vitest"
                return "jest/mocha"
        
        # Java
        if suffix == ".java" and ("Test" in file_path.stem or "Tests" in file_path.stem):
            return "junit"
        
        # C#
        if suffix == ".cs" and ("Test" in file_path.stem or "Tests" in file_path.stem):
            return "nunit/xunit"
        
        # Go
        if suffix == ".go" and file_path.stem.endswith("_test"):
            return "gotest"
        
        # Ruby
        if suffix == ".rb" and ("spec" in name or "test" in name):
            return "rspec"
        
        # PHP
        if suffix == ".php" and "Test" in file_path.stem:
            return "phpunit"
        
        return "unknown"
    
    def _determine_module(self, file_path: Path) -> str:
        """Determine the module/component from file path."""
        relative_path = file_path.relative_to(self.repo)
        parts = relative_path.parts
        
        # Find the first non-test directory
        for i, part in enumerate(parts):
            if part.lower() not in ["test", "tests", "__tests__", "spec", "specs"]:
                if i + 1 < len(parts):
                    return parts[i + 1] if parts[i] in ["src", "lib"] else parts[i]
                return part
        
        return "root"


def main():
    """Main entry point for CLI execution."""
    if len(sys.argv) < 2:
        print("Usage: extract-test-inventory.py <repo_path>", file=sys.stderr)
        sys.exit(1)
    
    repo_path = sys.argv[1]
    
    try:
        inventory = TestInventory(repo_path)
        results = inventory.catalog_all()
        print(json.dumps(results, indent=2))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
