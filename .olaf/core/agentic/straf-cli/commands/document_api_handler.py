"""
Document API command handler - Comprehensive API documentation generation

This handler demonstrates:
- Multi-stage workflow with code analysis and agentic generation
- Tree-sitter based API discovery for multiple languages
- Parallel documentation, test, and specification generation
- CSV-based test data generation
- Support for REST, SOAP, and GraphQL APIs

The 'document-api' command showcases a production-ready workflow:
1. Discovery Agent: Scans repository for API endpoints across languages
2. Analysis Agents: Parallel deep analysis of each endpoint (workflow + think tools)
3. Generation Agents: Parallel creation of docs, tests, specs, and test data
4. Report Agent: Consolidates results with token tracking

Usage Examples:
    # Document REST APIs from a repository
    python cli.py document-api --repo ./my-api --output ./docs
    
    # Include existing documentation for cross-reference
    python cli.py document-api --repo ./my-api --output ./docs \\
        --doc-folder ./docs/api
    
    # Include existing tests for validation
    python cli.py document-api --repo ./my-api --output ./docs \\
        --test-folder ./tests
    
    # Include existing specs (Swagger/WSDL)
    python cli.py document-api --repo ./my-api --output ./docs \\
        --spec-folder ./specs
    
    # Verbose mode with detailed progress
    python cli.py --verbose document-api --repo ./my-api --output ./docs

Key Features:
    - Multi-language support: Java, Python, Go, C#, C/C++
    - Multi-API type: REST, SOAP, GraphQL
    - Tree-sitter based AST parsing for accuracy
    - Parallel processing with workflow orchestration
    - Test generation: Postman, SoapUI, GraphQL queries
    - Specification generation: OpenAPI, WSDL, GraphQL SDL
    - CSV test data with structured format
    - Token usage tracking and cost estimation

Requirements: 4.2, 4.3, tree-sitter, pyyaml
"""

import argparse
from typing import Any, Dict, List, Optional
import sys
from pathlib import Path
import os
import json
from datetime import datetime

# Import utilities
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger
from strands_errors import WorkflowError

logger = get_logger()


def handle_document_api(args: argparse.Namespace, config: Any) -> int:
    """
    Handle the 'document-api' command - Comprehensive API documentation generation
    
    This command implements a three-stage workflow for generating verified,
    up-to-date API documentation by analyzing source code:
    
    STAGE 1: DISCOVERY & INVENTORY (Python + tree-sitter)
    -------------------------------------------------------
    - Scan repository for API endpoints using tree-sitter AST parsing
    - Support for Java (Spring Boot, JAX-RS), Python (Flask, FastAPI, Django),
      Go (net/http, Gin, Echo), C# (ASP.NET Core), C/C++ (REST frameworks)
    - Extract API signatures: endpoints, methods, parameters, responses
    - Cross-reference with existing documentation, tests, and specs
    - Create inventory table with coverage markers
    
    STAGE 2: ANALYSIS & GENERATION (Parallel agentic workflow)
    -----------------------------------------------------------
    - Analysis Agents (parallel): Deep code analysis per endpoint
    - Documentation Agents (parallel): Generate/update Markdown docs
    - Test Agents (parallel): Generate Postman/SoapUI/GraphQL tests
    - Specification Agents (parallel): Generate OpenAPI/WSDL/GraphQL schemas
    - Test Data Agent: Generate CSV files with sample data
    - Uses workflow tool for orchestration and think tool for complex analysis
    
    STAGE 3: SAVE & REPORT (Python)
    --------------------------------
    - Save all artifacts with timestamps (YYYYMMDD_HHMMSS)
    - Generate comprehensive report with token usage and costs
    - Summary of APIs discovered, documented, tested, specified
    
    Args:
        args: Parsed command-line arguments containing:
            - repo: Repository path to analyze
            - output: Output folder for generated files
            - doc_folder: Optional existing documentation folder
            - spec_folder: Optional existing specification folder
            - test_folder: Optional existing test folder
        config: CLI configuration object
        
    Returns:
        Exit code (0 for success, non-zero for error)
        
    Examples:
        # Basic usage
        python cli.py document-api --repo ./my-service --output ./api-docs
        
        # With existing artifacts for cross-reference
        python cli.py document-api \\
            --repo ./my-service \\
            --output ./api-docs \\
            --doc-folder ./existing-docs \\
            --spec-folder ./swagger \\
            --test-folder ./tests
        
        # Verbose mode with detailed logging
        python cli.py --verbose document-api \\
            --repo ./complex-api \\
            --output ./generated-docs
    
    Output:
        The command displays:
        - Stage progress indicators
        - API discovery statistics by language and type
        - Parallel generation progress
        - Final summary with file paths
        - Token usage and cost estimation
    
    Error Handling:
        - Repository not found: Clear error with path validation
        - No APIs discovered: Warning with supported languages list
        - Partial generation: Saves completed artifacts, reports failures
        - Stage failure: Error with specific stage and recovery options
    """
    try:
        # Import the API documentation orchestrator
        from agents.api_documentation_agents import APIDocumentationOrchestrator
        
        logger.info("Initializing API documentation workflow")
        
        # Validate inputs
        if not _validate_inputs(args):
            return 1
        
        # Display workflow information
        _display_workflow_header(args, config)
        
        # Create the orchestrator
        logger.info("Creating API documentation orchestrator")
        orchestrator = APIDocumentationOrchestrator(
            model_id=config['default_model'],
            profile_name=config['aws_profile'],
            region=config['bedrock_region'],
            memory_dir=config.get('memory_dir')
        )
        
        # Parse generate options
        generate_options = getattr(args, 'generate', ['all'])
        if 'all' in generate_options:
            generate = {'docs': True, 'tests': True, 'specs': True, 'data': True}
        else:
            generate = {
                'docs': 'docs' in generate_options,
                'tests': 'tests' in generate_options,
                'specs': 'specs' in generate_options,
                'data': 'data' in generate_options
            }
        
        # Execute the three-stage workflow
        logger.info("Starting API documentation workflow")
        result = orchestrator.execute_workflow(
            repo_path=args.repo,
            output_folder=args.output,
            doc_folder=getattr(args, 'doc_folder', None),
            spec_folder=getattr(args, 'spec_folder', None),
            test_folder=getattr(args, 'test_folder', None),
            limit=getattr(args, 'limit', None),
            generate=generate,
            verbose=config.get('log_level') == 'DEBUG'
        )
        
        # Display results
        if result['success']:
            _display_success_report(result, config)
            logger.info("API documentation workflow completed successfully")
            return 0
        else:
            _display_failure_report(result)
            logger.error("API documentation workflow completed with errors")
            return 1
        
    except ImportError as e:
        logger.error(f"Failed to import API documentation agents: {e}")
        print(f"Error: Failed to import API documentation agents")
        print("Make sure agents/api_documentation_agents.py is implemented")
        print(f"Details: {e}")
        return 1
    
    except WorkflowError as e:
        logger.error(f"Workflow error: {e}")
        _display_workflow_error(e)
        return 1
    
    except KeyboardInterrupt:
        logger.info("\nWorkflow cancelled by user")
        print("\n\nAPI documentation workflow cancelled by user")
        print("Note: Partial results may be saved in the output folder")
        return 130
    
    except Exception as e:
        logger.error(f"Unexpected error during API documentation: {e}", exc_info=True)
        _display_unexpected_error(e, config)
        return 1


def _validate_inputs(args: argparse.Namespace) -> bool:
    """
    Validate command-line inputs
    
    Args:
        args: Parsed arguments
        
    Returns:
        True if valid, False otherwise
    """
    # Validate repository path
    if not os.path.exists(args.repo):
        logger.error(f"Repository not found: {args.repo}")
        print(f"Error: Repository path does not exist: {args.repo}")
        return False
    
    if not os.path.isdir(args.repo):
        logger.error(f"Repository path is not a directory: {args.repo}")
        print(f"Error: Repository path must be a directory: {args.repo}")
        return False
    
    # Validate optional documentation folder if provided
    if hasattr(args, 'doc_folder') and args.doc_folder:
        if not os.path.exists(args.doc_folder):
            logger.warning(f"Documentation folder not found: {args.doc_folder}")
            print(f"Warning: Documentation folder not found (will be ignored): {args.doc_folder}")
            args.doc_folder = None
    
    # Validate optional specification folder if provided
    if hasattr(args, 'spec_folder') and args.spec_folder:
        if not os.path.exists(args.spec_folder):
            logger.warning(f"Specification folder not found: {args.spec_folder}")
            print(f"Warning: Specification folder not found (will be ignored): {args.spec_folder}")
            args.spec_folder = None
    
    # Validate optional test folder if provided
    if hasattr(args, 'test_folder') and args.test_folder:
        if not os.path.exists(args.test_folder):
            logger.warning(f"Test folder not found: {args.test_folder}")
            print(f"Warning: Test folder not found (will be ignored): {args.test_folder}")
            args.test_folder = None
    
    # Create output folder if it doesn't exist
    try:
        os.makedirs(args.output, exist_ok=True)
        logger.info(f"Output folder ready: {args.output}")
    except Exception as e:
        logger.error(f"Failed to create output folder: {e}")
        print(f"Error: Could not create output folder: {args.output}")
        print(f"Details: {e}")
        return False
    
    return True


def _display_workflow_header(args: argparse.Namespace, config: Any) -> None:
    """Display workflow header with configuration"""
    print("\n" + "="*80)
    print("API DOCUMENTATION GENERATION WORKFLOW")
    print("="*80)
    print(f"Repository:       {args.repo}")
    print(f"Output Folder:    {args.output}")
    if hasattr(args, 'doc_folder') and args.doc_folder:
        print(f"Existing Docs:    {args.doc_folder}")
    if hasattr(args, 'spec_folder') and args.spec_folder:
        print(f"Existing Specs:   {args.spec_folder}")
    if hasattr(args, 'test_folder') and args.test_folder:
        print(f"Existing Tests:   {args.test_folder}")
    print(f"Model:            {config['default_model']}")
    print("="*80)
    print()
    print("Workflow Stages:")
    print("  1. Discovery      - Scan repository for API endpoints (tree-sitter)")
    print("  2. Analysis       - Parallel analysis and generation (agents)")
    print("  3. Save & Report  - Write artifacts and generate report")
    print()
    print("Supported:")
    print("  Languages: Java, Python, Go, C#, C/C++")
    print("  API Types: REST, SOAP, GraphQL")
    print("  Outputs:   Docs (MD), Tests (Postman/SoapUI), Specs (OpenAPI/WSDL), Data (CSV)")
    print("="*80)
    print()


def _display_success_report(result: Dict[str, Any], config: Any) -> None:
    """Display success report with statistics"""
    print()
    print("="*80)
    print("API DOCUMENTATION GENERATION COMPLETED SUCCESSFULLY")
    print("="*80)
    print()
    
    # API Discovery Summary
    if 'discovery' in result:
        discovery = result['discovery']
        print("API Discovery Summary:")
        print(f"  Total APIs Found: {discovery.get('total_apis', 0)}")
        
        if 'by_type' in discovery:
            print("  By Type:")
            for api_type, count in discovery['by_type'].items():
                print(f"    {api_type}: {count}")
        
        if 'by_language' in discovery:
            print("  By Language:")
            for lang, count in discovery['by_language'].items():
                print(f"    {lang}: {count}")
        print()
    
    # Generation Summary
    if 'generation' in result:
        generation = result['generation']
        print("Generation Summary:")
        print(f"  APIs Documented:  {generation.get('documented', 0)}")
        print(f"  Tests Generated:  {generation.get('tests_generated', 0)}")
        print(f"  Specs Generated:  {generation.get('specs_generated', 0)}")
        print(f"  Test Data Files:  {generation.get('test_data_files', 0)}")
        print()
    
    # Output Files
    if 'output_files' in result:
        print("Generated Files:")
        for file_path in result['output_files']:
            print(f"  - {file_path}")
        print()
    
    # Token Usage (if verbose)
    if config.get('log_level') == 'DEBUG' and 'token_usage' in result:
        tokens = result['token_usage']
        print("Token Usage:")
        print(f"  Input Tokens:     {tokens.get('input', 0):,}")
        print(f"  Output Tokens:    {tokens.get('output', 0):,}")
        print(f"  Total Tokens:     {tokens.get('total', 0):,}")
        if 'estimated_cost' in tokens:
            print(f"  Estimated Cost:   ${tokens['estimated_cost']:.4f}")
        print()
    
    # Execution Time
    if 'execution_time' in result:
        print(f"Total Execution Time: {result['execution_time']:.2f} seconds")
        print()
    
    print("="*80)


def _display_failure_report(result: Dict[str, Any]) -> None:
    """Display failure report with error details"""
    print()
    print("="*80)
    print("API DOCUMENTATION GENERATION COMPLETED WITH ERRORS")
    print("="*80)
    print()
    
    if 'error' in result:
        print(f"Error: {result['error']}")
        print()
    
    if 'partial_results' in result:
        print("Partial results were saved:")
        for file_path in result['partial_results']:
            print(f"  - {file_path}")
        print()
    
    print("Suggestions:")
    print("  - Check the logs for detailed error information")
    print("  - Verify the repository contains supported API code")
    print("  - Ensure all dependencies are installed")
    print("  - Try with --verbose flag for more details")
    print("="*80)


def _display_workflow_error(error: WorkflowError) -> None:
    """Display workflow-specific error information"""
    print()
    print("="*80)
    print("WORKFLOW ERROR")
    print("="*80)
    
    if hasattr(error, 'step'):
        print(f"Failed Stage: {error.step}")
    
    print(f"Error: {error}")
    print("="*80)
    print()
    
    # Provide context-specific suggestions
    error_msg = str(error).lower()
    
    if 'discovery' in error_msg or 'no apis found' in error_msg:
        print("Suggestions:")
        print("  - Verify the repository contains API code")
        print("  - Supported languages: Java, Python, Go, C#, C/C++")
        print("  - Supported frameworks: Spring Boot, Flask, FastAPI, ASP.NET Core, etc.")
        print("  - Check that API files are not in excluded directories (node_modules, venv, etc.)")
    
    elif 'analysis' in error_msg:
        print("Suggestions:")
        print("  - The code may have syntax errors or be incomplete")
        print("  - Try analyzing a smaller subset of the repository")
        print("  - Check that all dependencies are properly configured")
    
    elif 'generation' in error_msg:
        print("Suggestions:")
        print("  - Ensure the output folder has write permissions")
        print("  - Check available disk space")
        print("  - Verify model access and quotas")
    
    print()


def _display_unexpected_error(error: Exception, config: Any) -> None:
    """Display unexpected error information"""
    print()
    print("="*80)
    print("UNEXPECTED ERROR")
    print("="*80)
    print(f"An unexpected error occurred: {error}")
    print("="*80)
    print()
    print("Please check the logs for more details.")
    
    if config.get('log_level') == 'DEBUG':
        import traceback
        print("\nFull traceback:")
        traceback.print_exc()
    
    print()


def get_repo_info(repo_path: str) -> Dict[str, Any]:
    """
    Get basic information about a repository
    
    Args:
        repo_path: Path to repository
        
    Returns:
        Dictionary with repository information
    """
    try:
        # Count files by extension
        extensions = {}
        total_files = 0
        
        for root, dirs, files in os.walk(repo_path):
            # Skip common exclude directories
            dirs[:] = [d for d in dirs if d not in [
                'node_modules', 'venv', '.venv', '__pycache__', 
                '.git', 'build', 'dist', 'target'
            ]]
            
            for file in files:
                total_files += 1
                ext = os.path.splitext(file)[1]
                if ext:
                    extensions[ext] = extensions.get(ext, 0) + 1
        
        return {
            'exists': True,
            'total_files': total_files,
            'extensions': extensions
        }
    except Exception as e:
        logger.error(f"Failed to get repo info for {repo_path}: {e}")
        return {
            'exists': False,
            'error': str(e)
        }
