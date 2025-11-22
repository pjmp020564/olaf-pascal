#!/usr/bin/env python3
"""Test function-level coverage detection"""

import sys
from pathlib import Path

# Add STRAF to path
sys.path.insert(0, str(Path(__file__).parent / '.olaf' / 'core' / 'agentic' / 'straf'))

from risk_based_test_pipeline import CoverageAnalyzer

def test_go_coverage():
    """Test Go function detection"""
    print("=" * 60)
    print("Testing Go (main.go)")
    print("=" * 60)
    
    analyzer = CoverageAnalyzer(Path.cwd())
    result = analyzer._analyze_function_coverage('.olaf/core/scripts/olaf/main.go', 'go')
    
    print(f"✓ Total testable functions: {result['total_testable']}")
    print(f"✓ Total tested functions: {result['total_tested']}")
    print(f"✓ Function coverage: {result['function_coverage']:.1f}%")
    print(f"✓ CLI functions (excluded): {len(result['cli_functions'])}")
    print(f"\nTestable functions: {result['testable_functions'][:5]}...")
    print(f"Tested functions: {result['tested_functions'][:5]}...")
    print(f"CLI excluded: {result['cli_functions'][:3]}...")
    

def test_python_coverage():
    """Test Python function detection"""
    print("\n" + "=" * 60)
    print("Testing Python (calculator.py)")
    print("=" * 60)
    
    analyzer = CoverageAnalyzer(Path.cwd())
    result = analyzer._analyze_function_coverage('test-code/calculator.py', 'python')
    
    print(f"✓ Total testable functions: {result['total_testable']}")
    print(f"✓ Total tested functions: {result['total_tested']}")
    print(f"✓ Function coverage: {result['function_coverage']:.1f}%")
    print(f"\nTestable functions: {result.get('testable_functions', [])}...")


def test_typescript_coverage():
    """Test TypeScript function detection"""
    print("\n" + "=" * 60)
    print("Testing TypeScript (extension.ts)")
    print("=" * 60)
    
    analyzer = CoverageAnalyzer(Path.cwd())
    result = analyzer._analyze_function_coverage('vscode-extension/src/extension.ts', 'typescript')
    
    print(f"✓ Total testable functions: {result['total_testable']}")
    print(f"✓ Total tested functions: {result['total_tested']}")
    print(f"✓ Function coverage: {result['function_coverage']:.1f}%")
    print(f"\nTestable functions: {result.get('testable_functions', [])[:5]}...")


if __name__ == '__main__':
    test_go_coverage()
    test_python_coverage()
    test_typescript_coverage()
    
    print("\n" + "=" * 60)
    print("✓ All tests completed successfully!")
    print("=" * 60)
