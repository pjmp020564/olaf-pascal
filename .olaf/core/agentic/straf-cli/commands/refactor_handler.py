"""
Refactor command handler - Iterative code maintainability improvement

This handler demonstrates:
- Parallel analysis of code invariants, logic, dependencies, tests, and maintainability
- Iterative refactoring with unit test validation
- SRP (Single Responsibility Principle) enforcement
- Bug detection and tracking
- Point-in-time versioning with rollback capability

Usage Examples:
    python cli.py refactor --file src/utils.py
    python cli.py refactor --file src/complex_module.py --max-cycles 3
    python cli.py refactor --file src/service.py --output-dir .olaf/work/refactor

Requirements: Maintainability improvement through iterative refactoring
"""

import argparse
from typing import Any
import sys
from pathlib import Path
import os

# Import utilities
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger
from strands_errors import WorkflowError

logger = get_logger()


def handle_refactor(args: argparse.Namespace, config: Any) -> int:
    """
    Handle the 'refactor' command - Iterative maintainability improvement
    
    Phase 1: Parallel Analysis
    - Code invariants (what must remain true)
    - Logic flow and structure
    - Upstream dependencies (who uses this)
    - Downstream dependencies (what this uses)
    - Test presence and quality
    - Maintainability issues (SRP, documentation)
    
    Phase 2: Iterative Refactoring
    - Identify improvement opportunities
    - Pick simplest improvement
    - Run existing unit tests
    - Add tests if needed for refactor
    - Test and fix tests (not code)
    - Note bugs in detected-potential-bug-list
    - Refactor code on precise point
    - Retest working unit tests
    - If success: save point-in-time, loop
    - If fail (3 attempts): rollback to previous
    - Continue until maintainability goals reached or 5 cycles
    
    Phase 3: Finalization
    - Copy last successful version to original file
    - Save all refactored files (including new SRP-split files)
    - Save work to .olaf/work/refactor/YYYYMMDD-HHmm-<filename>-success/failure
    - Compare final invariants with initial
    
    Args:
        args: Parsed command-line arguments
        config: CLI configuration object
        
    Returns:
        Exit code (0 for success, non-zero for error)
    """
    try:
        from agents.refactor_agents import RefactorOrchestrator
        
        logger.info("Initializing refactor workflow")
        
        # Validate input file
        if not os.path.exists(args.file):
            logger.error(f"Input file not found: {args.file}")
            print(f"Error: File '{args.file}' does not exist")
            return 1
        
        # Display workflow information
        print("\n" + "="*80)
        print("CODE REFACTOR WORKFLOW")
        print("="*80)
        print(f"Target File:   {args.file}")
        print(f"Max Cycles:    {args.max_cycles}")
        print(f"Model:         {config['default_model']}")
        print("="*80)
        print()
        
        # Create orchestrator
        logger.info("Creating refactor orchestrator")
        orchestrator = RefactorOrchestrator(
            model_id=config['default_model'],
            profile_name=config['aws_profile'],
            region=config['bedrock_region'],
            max_cycles=args.max_cycles
        )
        
        print("Workflow Phases:")
        print("  1. Parallel Analysis  - Invariants, logic, deps, tests, maintainability")
        print("  2. Iterative Refactor - Test-driven improvements with rollback")
        print("  3. Finalization       - Save results and compare invariants")
        print()
        
        # Execute workflow
        logger.info("Starting refactor workflow")
        print("Executing workflow...")
        print("-"*80)
        
        result = orchestrator.execute_refactor(
            file_path=args.file,
            output_dir=args.output_dir
        )
        
        print("-"*80)
        print()
        
        # Display results
        if result['success']:
            print("[OK] Refactor workflow completed successfully!")
            print()
            print("="*80)
            print("REFACTOR SUMMARY")
            print("="*80)
            print(result['summary'])
            print("="*80)
            print()
            print(f"Cycles completed: {result['cycles_completed']}/{args.max_cycles}")
            print(f"Files modified/created:")
            if result['files_created']:
                for f in result['files_created']:
                    print(f"  - {f}")
            print()
            
            logger.info("Refactor workflow completed successfully")
            return 0
        else:
            logger.error("Refactor workflow completed with issues")
            print("[!] Refactor workflow completed with issues")
            print(f"Reason: {result.get('reason', 'Unknown')}")
            return 1
        
    except ImportError as e:
        logger.error(f"Failed to import refactor agents: {e}")
        print(f"Error: Failed to import refactor agents")
        print("Make sure agents/refactor_agents.py is implemented")
        return 1
    
    except WorkflowError as e:
        logger.error(f"Workflow error: {e}")
        print()
        print("="*80)
        print("WORKFLOW ERROR")
        print("="*80)
        print(f"Error: {e}")
        print("="*80)
        return 1
    
    except KeyboardInterrupt:
        logger.info("\nWorkflow cancelled by user")
        print("\n\nWorkflow cancelled by user")
        return 130
    
    except Exception as e:
        logger.error(f"Unexpected error during refactor: {e}", exc_info=True)
        print(f"Error: {e}")
        return 1
