"""
Multi-Persona Analysis command handler

This handler orchestrates comprehensive multi-persona analysis of multi-repository solutions.

Workflow:
1. Discovers all repositories in solution directory
2. For each repository:
   - Scans structure and content
   - Analyzes from Developer perspective
   - Analyzes from Tester perspective
   - Analyzes from Architect perspective
   - Analyzes from Business perspective
   - Analyzes from DevOps perspective
   - Saves per-repo analysis document
3. Synthesizes solution-level analysis considering all repo analyses
4. Generates comprehensive final report

Usage Examples:
    # Basic analysis
    python cli.py multi-persona --solution ./your-repos --output analysis.md
    
    # With custom prompts
    python cli.py multi-persona --solution ./your-repos --output analysis.md --prompts custom.json

Output:
    - Main report: analysis.md
    - Per-repo reports: analysis_repo1_analysis.md, analysis_repo2_analysis.md, etc.

Requirements: 4.2, 4.3
"""

import argparse
from typing import Any
import sys
from pathlib import Path
import os

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger
from strands_errors import WorkflowError

logger = get_logger()


def handle_multi_persona(args: argparse.Namespace, config: Any) -> int:
    """Handle the 'multi-persona' command"""
    try:
        from agents.multi_persona_analysis_agents import MultiPersonaAnalysisOrchestrator
        
        logger.info("Initializing multi-persona analysis workflow")
        
        # Validate solution path
        if not os.path.exists(args.solution):
            logger.error(f"Solution path not found: {args.solution}")
            print(f"Error: Solution path '{args.solution}' does not exist")
            return 1
        
        if not os.path.isdir(args.solution):
            logger.error(f"Solution path is not a directory: {args.solution}")
            print(f"Error: '{args.solution}' is not a directory")
            return 1
        
        # Display workflow information
        print("\n" + "=" * 80)
        print("MULTI-PERSONA SOLUTION ANALYSIS")
        print("=" * 80)
        print(f"Solution Path: {os.path.abspath(args.solution)}")
        print(f"Output File:   {args.output}")
        print(f"Model:         {config['default_model']}")
        print("=" * 80)
        print()
        
        # Load custom prompts if provided
        custom_prompts = None
        if hasattr(args, 'prompts_file') and args.prompts_file:
            try:
                import json
                with open(args.prompts_file, 'r') as f:
                    custom_prompts = json.load(f)
                logger.info(f"Loaded custom prompts from {args.prompts_file}")
                print(f"Using custom prompts from: {args.prompts_file}")
                print()
            except Exception as e:
                logger.warning(f"Failed to load custom prompts: {e}")
                print(f"Warning: Could not load prompts file, using defaults")
                print()
        
        # Create orchestrator
        logger.info("Creating multi-persona analysis orchestrator")
        orchestrator = MultiPersonaAnalysisOrchestrator(
            model_id=config['default_model'],
            profile_name=config['aws_profile'],
            region=config['bedrock_region'],
            custom_prompts=custom_prompts
        )
        
        print("Multi-Persona Onboarding Documentation Workflow:")
        print("  [1/4] Repository Discovery & Solution Overview")
        print("  [2/4] Per-Repository Analysis (5 personas per repo)")
        print("        - Developer: How to develop and work with the code")
        print("        - Tester: How to test and quality processes")
        print("        - Architect: How it's designed and why")
        print("        - Business: What it does and business value")
        print("        - DevOps: How to deploy and operate")
        print("  [3/4] Solution-Level Synthesis")
        print("  [4/4] Generate Comprehensive Onboarding Documentation")
        print()
        
        # Execute workflow
        logger.info("Starting multi-persona analysis workflow")
        print("Executing workflow...")
        print("=" * 80)
        
        result = orchestrator.analyze_solution(
            solution_path=args.solution,
            output_file=args.output
        )
        
        print("=" * 80)
        print()
        
        # Display results
        if result['success']:
            print("[OK] Multi-persona analysis completed successfully!")
            print()
            print("=" * 80)
            print("ANALYSIS SUMMARY")
            print("=" * 80)
            print(f"\n📁 Repositories Analyzed: {result['repositories_analyzed']}")
            print(f"👥 Personas: {', '.join(result['personas'])}")
            print(f"📊 Total Analyses: {result['repositories_analyzed'] * len(result['personas'])}")
            print()
            print(f"📄 Main Report: {result['output_file']}")
            print()
            
            # List per-repo reports
            base_name = os.path.splitext(result['output_file'])[0]
            print("📋 Per-Repository Reports:")
            for repo_name in result['all_analyses'].keys():
                repo_file = f"{base_name}_{repo_name}_analysis.md"
                print(f"   - {repo_file}")
            print()
            
            print(f"⏱️  Total Duration: {result['workflow_metadata']['total_duration_seconds']}s")
            print()
            
            print("Onboarding Documentation includes:")
            print("  [OK] Solution Overview (what it does)")
            print("  [OK] Executive Summary (how it works together)")
            print("  [OK] Developer Guide (how to develop)")
            print("  [OK] Tester Guide (how to test)")
            print("  [OK] Architect Guide (how it's designed)")
            print("  [OK] Business Guide (what it provides)")
            print("  [OK] DevOps Guide (how to deploy/operate)")
            print()
            
            logger.info("Multi-persona analysis workflow completed successfully")
            return 0
        else:
            logger.error(f"Multi-persona analysis failed: {result.get('error', 'Unknown error')}")
            print("[X] Multi-persona analysis failed")
            print()
            print(f"Error: {result.get('error', 'Unknown error')}")
            return 1
        
    except ImportError as e:
        logger.error(f"Failed to import multi-persona analysis agents: {e}")
        print(f"Error: Failed to import multi-persona analysis agents")
        print(f"Details: {e}")
        return 1
    
    except WorkflowError as e:
        logger.error(f"Workflow error: {e}")
        print()
        print("=" * 80)
        print("WORKFLOW ERROR")
        print("=" * 80)
        print(f"Error: {e}")
        print("=" * 80)
        return 1
    
    except KeyboardInterrupt:
        logger.info("\nMulti-persona analysis cancelled by user")
        print("\n\nWorkflow cancelled by user")
        return 130
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        print()
        print("=" * 80)
        print("UNEXPECTED ERROR")
        print("=" * 80)
        print(f"An unexpected error occurred: {e}")
        print("=" * 80)
        return 1
