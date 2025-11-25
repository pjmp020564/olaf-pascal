"""
JSDoc Generation Handler - Inline code documentation

Generates comprehensive JSDoc comments for source files.
Quality target: Match commit-d02da43 JSDoc standards.

Features:
- Parallel processing of multiple files
- Comprehensive JSDoc with @param, @returns, @throws, @example, @remarks
- Based on actual code behavior
- No invention - only documents what exists

Usage:
    python cli.py jsdoc-gen --repo ./my-project --output ./jsdoc-output
"""

import argparse
import os
import subprocess
from typing import Any
from pathlib import Path
import sys
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger
from strands_errors import WorkflowError

logger = get_logger()


def create_git_branch(repo_path: str, branch_name: str) -> bool:
    """
    Create a git branch for documentation changes
    
    Args:
        repo_path: Path to repository
        branch_name: Name of branch to create
        
    Returns:
        True if branch created successfully, False otherwise
    """
    try:
        # Check if git repo
        result = subprocess.run(
            ['git', 'rev-parse', '--git-dir'],
            cwd=repo_path,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            logger.warning(f"Not a git repository: {repo_path}")
            return False
        
        # Check for uncommitted changes
        result = subprocess.run(
            ['git', 'status', '--porcelain'],
            cwd=repo_path,
            capture_output=True,
            text=True
        )
        
        if result.stdout.strip():
            logger.warning("Repository has uncommitted changes")
            print("⚠️  Warning: Repository has uncommitted changes")
            print("   Consider committing or stashing before proceeding")
            response = input("   Continue anyway? (y/N): ")
            if response.lower() != 'y':
                return False
        
        # Create branch
        result = subprocess.run(
            ['git', 'checkout', '-b', branch_name],
            cwd=repo_path,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            logger.info(f"Created git branch: {branch_name}")
            return True
        else:
            # Branch might already exist, try to checkout
            result = subprocess.run(
                ['git', 'checkout', branch_name],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                logger.info(f"Checked out existing branch: {branch_name}")
                return True
            else:
                logger.error(f"Failed to create/checkout branch: {result.stderr}")
                return False
                
    except FileNotFoundError:
        logger.warning("Git not found in PATH")
        return False
    except Exception as e:
        logger.error(f"Error creating git branch: {e}")
        return False


def handle_jsdoc_gen(args: argparse.Namespace, config: Any) -> int:
    """
    Handle jsdoc-gen command - Generate inline JSDoc documentation
    
    Workflow:
    1. Analyze repository structure
    2. Generate JSDoc for JavaScript/TypeScript files (parallel)
    3. Save documented files to output directory
    
    Args:
        args: Command arguments (repo, output)
        config: CLI configuration
        
    Returns:
        Exit code (0 for success)
    """
    try:
        from agents.comprehensive_doc_agents import JSDocOrchestrator
        
        logger.info("Starting JSDoc generation")
        
        # Validate repository
        if not os.path.exists(args.repo):
            print(f"Error: Repository '{args.repo}' not found")
            return 1
        
        if not os.path.isdir(args.repo):
            print(f"Error: '{args.repo}' is not a directory")
            return 1
        
        # Create git branch if requested
        branch_created = False
        if not args.no_branch:
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            branch_name = f"docs-jsdoc-gen-{timestamp}"
            print("\n" + "=" * 80)
            print("GIT BRANCH CREATION")
            print("=" * 80)
            print(f"Creating branch: {branch_name}")
            
            if create_git_branch(args.repo, branch_name):
                print(f"[OK] Branch created: {branch_name}")
                branch_created = True
            else:
                print("⚠️  Could not create branch (continuing anyway)")
            print("=" * 80)
        
        # Determine output directory
        # If no output specified or output is same as repo, modify files in place
        if not args.output or os.path.abspath(args.output) == os.path.abspath(args.repo):
            output_dir = args.repo
            in_place = True
        else:
            output_dir = args.output
            in_place = False
        
        # Display info
        print("\n" + "=" * 80)
        print("JSDOC GENERATION")
        print("=" * 80)
        print(f"Repository:  {os.path.abspath(args.repo)}")
        if in_place:
            print(f"Mode:        IN-PLACE (modifying original files)")
        else:
            print(f"Output:      {output_dir}")
        print(f"Model:       {config['default_model']}")
        if branch_created:
            print(f"Git Branch:  {branch_name}")
        print("=" * 80)
        print("\nJSDoc Standards:")
        print("  [OK] Comprehensive @param descriptions")
        print("  [OK] Detailed @returns documentation")
        print("  [OK] @throws for error conditions")
        print("  [OK] @example with usage examples")
        print("  [OK] @remarks for implementation context")
        print("=" * 80)
        print()
        
        # Create orchestrator
        orchestrator = JSDocOrchestrator(
            model_id=config['default_model'],
            profile_name=config['aws_profile'],
            region=config['bedrock_region']
        )
        
        print("Workflow:")
        print("  1. Repository Analysis - Scanning structure")
        print("  2. JSDoc Generation - Processing files in parallel")
        print()
        print("Executing...")
        print()
        
        # Get max_files from args or default
        max_files = getattr(args, 'max_files', 10000)
        resume = not getattr(args, 'no_resume', False)
        
        # Execute
        result = orchestrator.generate_jsdoc(
            repo_path=args.repo,
            output_dir=output_dir,
            max_files=max_files,
            resume=resume
        )
        
        if result['success']:
            print("\n" + "=" * 80)
            print("[OK] JSDoc generation completed successfully!")
            print("=" * 80)
            print(f"📁 Output directory: {result['output_dir']}")
            print(f"📝 Files processed: {result['files_processed']}")
            print(f"⊘ Files skipped: {result['files_skipped']}")
            print(f"[X] Files failed: {result['files_failed']}")
            print(f"📊 Total files: {result['total_files']}")
            print(f"⏱️  Duration: {result['duration']:.1f}s ({result['duration']/60:.1f} minutes)")
            print(f"⚡ Rate: {result['files_processed']/(result['duration']/60):.1f} files/minute")
            print("=" * 80)
            print()
            
            # Display token usage summary
            if 'token_usage' in result:
                usage = result['token_usage']
                print("=" * 80)
                print("API USAGE & COST SUMMARY")
                print("=" * 80)
                print(f"Model:          {usage['model']}")
                print(f"API Calls:      {usage['api_calls']:,}")
                print(f"Input Tokens:   {usage['input_tokens']:,}")
                print(f"Output Tokens:  {usage['output_tokens']:,}")
                print(f"Total Tokens:   {usage['total_tokens']:,}")
                print(f"Estimated Cost: ${usage['estimated_cost_usd']:.4f} USD")
                print("=" * 80)
                print()
            
            # Display failed files details if any
            if result.get('files_failed', 0) > 0 and 'failed_files' in result:
                print("=" * 80)
                print("FAILED FILES DETAILS")
                print("=" * 80)
                for failed_file in result['failed_files']:
                    print(f"❌ {failed_file['file']}")
                    print(f"   Lines: {failed_file.get('lines', 'unknown')}")
                    print(f"   Est. Tokens: {failed_file.get('tokens', 'unknown'):,}")
                    print(f"   Reason: {failed_file.get('error', 'Unknown error')}")
                    print()
                print("=" * 80)
                print()
            
            logger.info("JSDoc generation completed successfully")
            print("\n✅ Exiting...")
            sys.stdout.flush()
            sys.stderr.flush()
            
            # Force cleanup of any background threads
            import threading
            print(f"Active threads: {threading.active_count()}")
            
            return 0
            
        elif result.get('partial'):
            print("\n" + "=" * 80)
            print("⚠️  JSDoc generation interrupted")
            print("=" * 80)
            print(f"📁 Output directory: {result['output_dir']}")
            print(f"⏱️  Duration: {result['duration']:.1f}s")
            print()
            print("Progress has been saved. Run the command again to resume.")
            print("=" * 80)
            print()
            return 130  # Standard exit code for Ctrl+C
        else:
            print(f"[X] Error: {result.get('error', 'Unknown error')}")
            return 1
            
    except ImportError as e:
        logger.error(f"Failed to import agents: {e}")
        print(f"Error: Failed to import comprehensive_doc_agents")
        return 1
    except WorkflowError as e:
        logger.error(f"Workflow error: {e}")
        print(f"\nWorkflow Error: {e}")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        print(f"\nUnexpected Error: {e}")
        return 1
