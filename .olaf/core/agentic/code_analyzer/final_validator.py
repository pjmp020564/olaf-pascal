#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Final Validation - Step 10

After refactoring, verify:
1. Code still builds successfully
2. All tests pass
3. Compare results against baseline
4. Report any regressions

This ensures refactoring didn't break functionality.
"""

import json
import sys
from pathlib import Path
from build_runner import BuildRunner
from test_runner import TestRunner


def load_baseline(baseline_file):
    """Load baseline results from JSON file."""
    try:
        with open(baseline_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Failed to load baseline: {e}")
        return None


def compare_results(baseline, final):
    """Compare final results against baseline."""
    issues = []
    improvements = []
    
    # Compare build
    if baseline['build']['success'] and not final['build']['success']:
        issues.append("❌ Build REGRESSION: Baseline built successfully, but final build fails")
    elif not baseline['build']['success'] and final['build']['success']:
        improvements.append("✅ Build FIXED: Baseline failed, final build succeeds")
    
    # Compare tests
    baseline_tests = baseline['tests']
    final_tests = final['tests']
    
    # Test count changes
    if final_tests['test_count'] < baseline_tests['test_count']:
        issues.append(f"⚠️  Test count DECREASED: {baseline_tests['test_count']} → {final_tests['test_count']}")
    elif final_tests['test_count'] > baseline_tests['test_count']:
        improvements.append(f"✅ Test count INCREASED: {baseline_tests['test_count']} → {final_tests['test_count']}")
    
    # Test pass rate
    baseline_pass_rate = (baseline_tests['passed'] / baseline_tests['test_count'] * 100) if baseline_tests['test_count'] > 0 else 0
    final_pass_rate = (final_tests['passed'] / final_tests['test_count'] * 100) if final_tests['test_count'] > 0 else 0
    
    if final_pass_rate < baseline_pass_rate - 1:  # Allow 1% tolerance
        issues.append(f"❌ Test pass rate DECREASED: {baseline_pass_rate:.1f}% → {final_pass_rate:.1f}%")
    elif final_pass_rate > baseline_pass_rate + 1:
        improvements.append(f"✅ Test pass rate INCREASED: {baseline_pass_rate:.1f}% → {final_pass_rate:.1f}%")
    
    # Specific test failures
    if final_tests['failed'] > baseline_tests['failed']:
        diff = final_tests['failed'] - baseline_tests['failed']
        issues.append(f"❌ More test failures: {baseline_tests['failed']} → {final_tests['failed']} (+{diff})")
    elif final_tests['failed'] < baseline_tests['failed']:
        diff = baseline_tests['failed'] - final_tests['failed']
        improvements.append(f"✅ Fewer test failures: {baseline_tests['failed']} → {final_tests['failed']} (-{diff})")
    
    return issues, improvements


def main():
    """Main entry point."""
    script_dir = Path(__file__).parent
    structure_file = script_dir / "refactoring_output" / "step3_code_structure.json"
    baseline_file = script_dir / "refactoring_output" / "baseline.json"
    
    if not structure_file.exists():
        print(f"Error: {structure_file} does not exist")
        sys.exit(1)
    
    if not baseline_file.exists():
        print(f"Error: {baseline_file} does not exist")
        print("Baseline validation (Step 4) must be run first")
        sys.exit(1)
    
    # Load baseline
    baseline = load_baseline(baseline_file)
    if not baseline:
        sys.exit(1)
    
    with open(structure_file, 'r') as f:
        structure = json.load(f)
    
    language = structure.get('language', 'unknown')
    source_file = Path(structure['file'])
    source_dir = source_file.parent
    
    print(f"\n{'='*80}")
    print(f"STEP 10: FINAL VALIDATION")
    print(f"{'='*80}")
    print(f"Language: {language}")
    print(f"Source Directory: {source_dir}")
    print(f"{'='*80}\n")
    
    final = {
        'language': language,
        'source_file': str(source_file),
        'source_dir': str(source_dir),
        'build': {},
        'tests': {}
    }
    
    # Step 1: Final build
    print("\n" + "="*80)
    print("PHASE 1: FINAL BUILD VERIFICATION")
    print("="*80 + "\n")
    
    build_runner = BuildRunner(language, source_dir)
    build_result = build_runner.run_build()
    
    final['build'] = {
        'success': build_result['success'],
        'errors': build_result.get('errors', []),
        'output': build_result.get('output', '')[:1000]
    }
    
    if not build_result['success']:
        print("\n❌ FINAL BUILD FAILED")
        print("This is a critical regression!")
    else:
        print("\n✅ Final build successful!")
    
    # Step 2: Final test run
    print("\n" + "="*80)
    print("PHASE 2: FINAL TEST RUN")
    print("="*80 + "\n")
    
    test_runner = TestRunner(language, source_dir)
    test_result = test_runner.run_tests()
    
    final['tests'] = {
        'success': test_result['success'],
        'test_count': test_result.get('test_count', 0),
        'passed': test_result.get('passed', 0),
        'failed': test_result.get('failed', 0),
        'output': test_result.get('output', '')[:2000]
    }
    
    # Step 3: Compare against baseline
    print("\n" + "="*80)
    print("PHASE 3: BASELINE COMPARISON")
    print("="*80 + "\n")
    
    issues, improvements = compare_results(baseline, final)
    
    # Print comparison
    print("BASELINE vs FINAL:")
    print("-" * 80)
    print(f"Build:        {('✅ PASS' if baseline['build']['success'] else '❌ FAIL'):15} → {('✅ PASS' if final['build']['success'] else '❌ FAIL')}")
    print(f"Test Count:   {baseline['tests']['test_count']:15} → {final['tests']['test_count']}")
    print(f"Tests Passed: {baseline['tests']['passed']:15} → {final['tests']['passed']}")
    print(f"Tests Failed: {baseline['tests']['failed']:15} → {final['tests']['failed']}")
    
    # Show issues
    if issues:
        print(f"\n{'='*80}")
        print("⚠️  REGRESSIONS DETECTED:")
        print("="*80)
        for issue in issues:
            print(f"  {issue}")
    
    # Show improvements
    if improvements:
        print(f"\n{'='*80}")
        print("✅ IMPROVEMENTS:")
        print("="*80)
        for improvement in improvements:
            print(f"  {improvement}")
    
    # Save final results
    final_file = script_dir / "refactoring_output" / "final_validation.json"
    try:
        with open(final_file, 'w', encoding='utf-8') as f:
            json.dump({
                'baseline': baseline,
                'final': final,
                'issues': issues,
                'improvements': improvements
            }, f, indent=2)
        print(f"\n✅ Final validation saved to: {final_file}")
    except Exception as e:
        print(f"❌ Failed to save final validation: {e}")
    
    # Final verdict
    print(f"\n{'='*80}")
    print("FINAL VERDICT")
    print("="*80)
    
    if not final['build']['success']:
        print("❌ REFACTORING FAILED: Code does not build")
        sys.exit(1)
    
    if issues:
        print(f"⚠️  REFACTORING COMPLETED WITH {len(issues)} REGRESSION(S)")
        print("Manual review required")
        sys.exit(1)
    
    if not final['tests']['success'] and baseline['tests']['success']:
        print("⚠️  REFACTORING COMPLETED BUT TESTS DEGRADED")
        print("Some tests that passed in baseline now fail")
        sys.exit(1)
    
    print("✅ REFACTORING SUCCESSFUL!")
    print("All checks passed - no regressions detected")
    
    if improvements:
        print(f"\nBonus: {len(improvements)} improvement(s) detected!")
    
    print()
    sys.exit(0)


if __name__ == "__main__":
    main()
