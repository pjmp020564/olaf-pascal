"""
External Documentation Handler - MkDocs documentation generation

Generates external documentation files:
- index.md: Project overview
- architecture.md: Technical architecture with Mermaid diagrams
- control-flow.md: Process flows and workflows
- use-cases.md: Functional use cases
- mkdocs.yml: MkDocs configuration

Quality target: Match commit-d02da43 external documentation.

Features:
- Parallel generation of all docs
- Mermaid diagrams based on actual code structure
- Source attribution for all claims
- Validation report

Usage:
    python cli.py doc-external --root ./my-project --output ./docs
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


def handle_doc_external(args: argparse.Namespace, config: Any) -> int:
    """
    Handle doc-external command - Generate external documentation
    
    Workflow:
    1. Analyze root folder structure
    2. Generate documentation files (parallel)
    3. Validate documentation quality
    4. Save to output directory
    
    Args:
        args: Command arguments (root, output)
        config: CLI configuration
        
    Returns:
        Exit code (0 for success)
    """
    try:
        from agents.comprehensive_doc_agents import ExternalDocsOrchestrator
        
        logger.info("Starting external documentation generation")
        
        # Validate root folder
        if not os.path.exists(args.root):
            print(f"Error: Root folder '{args.root}' not found")
            return 1
        
        if not os.path.isdir(args.root):
            print(f"Error: '{args.root}' is not a directory")
            return 1
        
        # Create git branch if requested
        branch_created = False
        if not args.no_branch:
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            branch_name = f"docs-external-docs-{timestamp}"
            print("\n" + "=" * 80)
            print("GIT BRANCH CREATION")
            print("=" * 80)
            print(f"Creating branch: {branch_name}")
            
            if create_git_branch(args.root, branch_name):
                print(f"[OK] Branch created: {branch_name}")
                branch_created = True
            else:
                print("⚠️  Could not create branch (continuing anyway)")
            print("=" * 80)
        
        # Normalize output path: enforce plural 'documentations'
        try:
            if hasattr(args, 'output') and isinstance(args.output, str):
                args.output = args.output.replace(os.sep + 'product' + os.sep + 'documentation' + os.sep,
                                                 os.sep + 'product' + os.sep + 'documentations' + os.sep)
                # Handle possible forward slashes in provided path
                args.output = args.output.replace('/product/documentation/', '/product/documentations/')
        except Exception:
            pass

        # Display info
        print("\n" + "=" * 80)
        print("EXTERNAL DOCUMENTATION GENERATION")
        print("=" * 80)
        print(f"Root Folder: {os.path.abspath(args.root)}")
        print(f"Output:      {args.output}")
        print(f"Model:       {config['default_model']}")
        if branch_created:
            print(f"Git Branch:  {branch_name}")
        
        # Display use case discovery mode
        use_cases_config = getattr(args, 'use_cases', None)
        if use_cases_config:
            print(f"Use Cases:   {use_cases_config} (guided/hybrid discovery)")
        else:
            print(f"Use Cases:   Auto-discovery mode")
        
        print("=" * 80)
        print("\nDocumentation Files:")
        print("  [OK] index.md - Project overview")
        print("  [OK] architecture.md - Technical architecture + Mermaid diagrams")
        print("  [OK] control-flow.md - Process flows + Mermaid diagrams")
        print("  [OK] use-cases.md - Functional use cases")
        print("  [OK] mkdocs.yml - MkDocs configuration")
        print("=" * 80)
        print()
        
        # Create orchestrator
        orchestrator = ExternalDocsOrchestrator(
            model_id=config['default_model'],
            profile_name=config['aws_profile'],
            region=config['bedrock_region']
        )
        
        print("Workflow:")
        print("  1. Repository Analysis - Scanning structure")
        print("  2. Documentation Generation - Creating files in parallel")
        print("  3. Validation - Checking quality and accuracy")
        print()
        print("Executing...")
        print()
        
        # Execute
        result = orchestrator.generate_external_docs(
            repo_path=args.root,
            output_dir=args.output,
            use_cases_config=use_cases_config,
            replace_all=getattr(args, 'replace_all', False)
        )
        
        if result['success']:
            # Phase 6: AI-Powered Validation Fixes
            try:
                from agents.validation_fix_agent import ValidationFixAgent
                
                validation_report_path = os.path.join(result['output_dir'], 'VALIDATION_REPORT.md')
                if os.path.exists(validation_report_path):
                    print()
                    print("=" * 80)
                    print("PHASE 6: AI-POWERED VALIDATION FIXES")
                    print("=" * 80)
                    logger.info("Starting AI-powered validation fixes")
                    
                    fix_agent = ValidationFixAgent(
                        model_id=config['default_model'],
                        profile_name=config['aws_profile'],
                        region=config['bedrock_region']
                    )
                    
                    fix_result = fix_agent.fix_documentation(
                        validation_report_path=validation_report_path,
                        docs_dir=result['output_dir'],
                        repo_path=args.root
                    )
                    
                    if fix_result['success']:
                        print(f"✅ Applied {fix_result['fixes_applied']} AI-powered fixes")
                        print(f"   Documents updated: {', '.join(fix_result['docs_fixed'])}")
                        print(f"   Tokens used: {fix_result['tokens_used']:,}")
                        logger.info(f"Validation fixes completed: {fix_result['summary']}")
                    else:
                        print("⚠️  Validation fixes encountered issues (documentation still usable)")
                        logger.warning("Validation fix agent encountered issues")
                    print("=" * 80)
                else:
                    logger.warning("Validation report not found, skipping AI fixes")
            except ImportError as e:
                logger.warning(f"Could not import validation fix agent: {e}")
            except Exception as e:
                logger.error(f"Error during validation fixes: {e}", exc_info=True)
                print(f"⚠️  Warning: Validation fixes failed ({e}), but documentation was generated successfully")
            
            # Print token usage summary after all phases complete
            if 'token_usage' in result:
                token_summary = result['token_usage']
                print()
                print("=" * 80)
                print("📊 TOKEN USAGE & COST SUMMARY")
                print("=" * 80)
                print(f"Total Input Tokens:  {token_summary['input_tokens']:,}")
                print(f"Total Output Tokens: {token_summary['output_tokens']:,}")
                print(f"Total Tokens:        {token_summary['total_tokens']:,}")
                print(f"Total API Calls:     {token_summary['api_calls']}")
                print(f"💰 Estimated Cost:   ${token_summary['estimated_cost_usd']:.4f}")
                print("=" * 80)
            
            print()
            print("[OK] External documentation generated successfully!")
            print()
            print(f"📁 Output directory: {result['output_dir']}")
            print(f"📝 Files generated: {result['docs_generated']}")
            print(f"⏱️  Duration: {result['duration']}s")
            print()
            print("Generated files:")
            print(f"  - {os.path.join(result['output_dir'], 'content', 'index.md')}")
            print(f"  - {os.path.join(result['output_dir'], 'content', 'architecture.md')}")
            print(f"  - {os.path.join(result['output_dir'], 'content', 'control-flow.md')}")
            print(f"  - {os.path.join(result['output_dir'], 'content', 'use-cases.md')}")
            print(f"  - {os.path.join(result['output_dir'], 'mkdocs.yml')}")
            print(f"  - {os.path.join(result['output_dir'], 'VALIDATION_REPORT.md')}")
            
            # Show use case validation report if generated
            if use_cases_config:
                print(f"  - {os.path.join(result['output_dir'], 'USE_CASE_VALIDATION_REPORT.md')}")
            
            print()
            print("Next steps:")
            print("  1. Review generated documentation")
            print("  2. Check VALIDATION_REPORT.md for issues")
            if branch_created:
                print(f"  3. Commit changes: git add . && git commit -m 'Add external documentation'")
                print(f"  4. Test the documentation")
                print(f"  5. Merge or create PR: git checkout main && git merge {branch_name}")
            print()
            print("To preview documentation locally:")
            print(f"  cd {result['output_dir']}")
            print("  mkdocs serve")
            print("  # Then open http://localhost:8000")
            print()
            logger.info("External documentation completed successfully")
            return 0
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
