"""
Run refactoring pipeline starting from Step 3 with a manually selected file.

Usage:
    python run_from_step3.py <file_path> [--verbose]
    
Example:
    python run_from_step3.py /c/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/agentic/straf/code_analysis_tools.py --verbose
"""

import sys
import json
from pathlib import Path
from auto_refactor import AutoRefactoringOrchestrator

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    file_path = sys.argv[1]
    verbose = "--verbose" in sys.argv
    
    file_path_obj = Path(file_path)
    
    if not file_path_obj.exists():
        print(f"❌ File not found: {file_path}")
        sys.exit(1)
    
    # Get repository path (parent directory)
    repo_path = file_path_obj.parent.parent.parent.parent.parent.parent  # Adjust as needed
    
    print("="*60)
    print("  REFACTORING PIPELINE (Starting from Step 3)")
    print("="*60)
    print(f"File: {file_path}")
    print(f"Repository: {repo_path}\n")
    
    # Create orchestrator
    orchestrator = AutoRefactoringOrchestrator(str(repo_path), auto_approve=False, verbose=verbose)
    
    # Manually set the selected file (skip steps 1-2)
    orchestrator.state['step'] = 2
    orchestrator.state['selected_file'] = {
        'file': str(file_path),
        'loc': 0,  # Will be calculated in step 3
        'modifications': 0,
        'contributor_count': 0
    }
    
    try:
        # Run from step 3 onwards
        orchestrator.step3_generate_plan()
        orchestrator.step4_baseline_validation()
        orchestrator.step5_llm_validation()
        orchestrator.step6_mechanical_extraction()
        orchestrator.step7_build_fixing()
        orchestrator.step8_di_and_tests()
        orchestrator.step9_test_validation()
        orchestrator.step10_final_validation()
        orchestrator.step11_generate_docs()
        
        print("\n" + "="*60)
        print("  ✅ REFACTORING COMPLETE")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Pipeline failed at step {orchestrator.state['step']}: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
