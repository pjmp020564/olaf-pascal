"""
Analyze command handler - Multi-step workflow with subagents

This handler demonstrates:
- Multi-stage workflow orchestration
- Specialized subagents for different tasks
- Memory passing between workflow stages
- Error handling and recovery in workflows

The 'analyze' command showcases a complete AWS Strands workflow pattern
with three specialized subagents working together:
1. Data Loader: Reads and validates input files
2. Analyzer: Extracts insights and patterns
3. Visualizer: Formats results into reports

Usage Examples:
    # Analyze a CSV file
    python cli.py analyze --file data.csv --output report.txt
    
    # Generate JSON format report
    python cli.py analyze --file data.json --output report.json --format json
    
    # Generate HTML report
    python cli.py analyze --file sales.txt --output report.html --format html
    
    # Use specific model
    python cli.py --model us.anthropic.claude-sonnet-4-20250514-v1:0 analyze --file data.csv
    
    # Verbose output to see workflow stages
    python cli.py --verbose analyze --file data.txt --output report.txt

Key Features:
    - Three-stage workflow: Load -> Analyze -> Visualize
    - Specialized subagents for each stage
    - Memory passing between stages
    - Multiple output formats (text, JSON, HTML)
    - Error handling with stage-level recovery
    - Progress tracking and logging

Requirements: 4.2, 4.3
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


def handle_analyze(args: argparse.Namespace, config: Any) -> int:
    """
    Handle the 'analyze' command - Multi-step workflow with subagents
    
    This command demonstrates a complete AWS Strands workflow pattern
    with multiple specialized subagents working together in sequence.
    
    The workflow consists of three stages:
    
    1. DATA LOADING (DataLoaderAgent):
       - Reads the input file
       - Validates data format and quality
       - Extracts basic statistics
       - Prepares data for analysis
    
    2. ANALYSIS (AnalyzerAgent):
       - Receives data from loader stage
       - Performs deep analysis to find insights
       - Identifies patterns and anomalies
       - Generates recommendations
    
    3. VISUALIZATION (VisualizerAgent):
       - Receives results from both previous stages
       - Formats findings into a professional report
       - Supports multiple output formats
       - Writes final report to file
    
    Memory is passed between stages to maintain context and enable
    each agent to build on the work of previous agents.
    
    Args:
        args: Parsed command-line arguments containing:
            - file: Input file path to analyze
            - output: Output file path for report
            - format: Output format (text, json, html)
        config: CLI configuration object
        
    Returns:
        Exit code (0 for success, non-zero for error)
        
    Examples:
        # Analyze a text file with sales data
        python cli.py analyze --file sales_data.txt --output report.txt
        
        # Analyze CSV and generate JSON report
        python cli.py analyze --file data.csv --output report.json --format json
        
        # Analyze with verbose logging to see each stage
        python cli.py --verbose analyze --file data.txt --output report.txt
        
        # Use a more powerful model for complex analysis
        python cli.py --model us.anthropic.claude-sonnet-4-20250514-v1:0 \\
            analyze --file complex_data.csv --output analysis.html --format html
    
    Output:
        The command displays:
        - Progress through each workflow stage
        - Executive summary of findings
        - Path to generated report file
        - Workflow statistics (duration, stages completed)
    
    Error Handling:
        - File not found: Clear error message with file path
        - Invalid format: Validation error with supported formats
        - Stage failure: Error with specific stage that failed
        - Partial results: Saves intermediate results when possible
    """
    try:
        # Import the analysis orchestrator
        from agents.analysis_agents import AnalysisOrchestrator
        
        logger.info("Initializing analysis workflow")
        
        # Validate input file exists
        if not os.path.exists(args.file):
            logger.error(f"Input file not found: {args.file}")
            print(f"Error: Input file '{args.file}' does not exist")
            return 1
        
        # Validate output format
        valid_formats = ['text', 'json', 'html']
        output_format = args.format.lower()
        if output_format not in valid_formats:
            logger.error(f"Invalid output format: {output_format}")
            print(f"Error: Invalid format '{output_format}'. Must be one of: {', '.join(valid_formats)}")
            return 1
        
        # Ensure output file has appropriate extension
        output_file = args.output
        if output_format == 'json' and not output_file.endswith('.json'):
            logger.warning(f"Output file doesn't have .json extension, but format is JSON")
        elif output_format == 'html' and not output_file.endswith('.html'):
            logger.warning(f"Output file doesn't have .html extension, but format is HTML")
        
        # Display workflow information
        print("\n" + "="*80)
        print("ANALYSIS WORKFLOW")
        print("="*80)
        print(f"Input File:    {args.file}")
        print(f"Output File:   {output_file}")
        print(f"Output Format: {output_format}")
        print(f"Model:         {config['default_model']}")
        print("="*80)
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
            except Exception as e:
                logger.warning(f"Failed to load custom prompts: {e}")
                print(f"Warning: Could not load prompts file, using defaults")
        
        # Create the orchestrator
        logger.info("Creating analysis orchestrator with subagents")
        orchestrator = AnalysisOrchestrator(
            model_id=config['default_model'],
            profile_name=config['aws_profile'],
            region=config['bedrock_region'],
            custom_prompts=custom_prompts
        )
        
        print("Workflow Stages:")
        print("  1. Data Loading   - Reading and validating input file")
        print("  2. Analysis       - Extracting insights and patterns")
        print("  3. Visualization  - Generating formatted report")
        print()
        
        # Execute the workflow
        logger.info("Starting workflow execution")
        print("Executing workflow...")
        print("-"*80)
        
        result = orchestrator.execute_workflow(
            input_file=args.file,
            output_file=output_file,
            output_format=output_format
        )
        
        print("-"*80)
        print()
        
        # Display results
        if result['success']:
            print("[OK] Workflow completed successfully!")
            print()
            print("="*80)
            print("EXECUTIVE SUMMARY")
            print("="*80)
            print(result['summary'])
            print("="*80)
            print()
            print(f"Full report saved to: {result['output_file']}")
            print()
            
            # Show stage statistics in verbose mode
            if config.get('log_level') == 'DEBUG':
                print("Workflow Statistics:")
                print(f"  Total Duration: {result['metadata']['total_duration_seconds']}s")
                print()
                print("Stage Durations:")
                for stage_name, stage_data in result['stages'].items():
                    if 'metadata' in stage_data:
                        duration = stage_data['metadata'].get('duration_seconds', 'N/A')
                        print(f"  {stage_name}: {duration}s")
                print()
            
            logger.info("Analysis workflow completed successfully")
            return 0
        else:
            logger.error("Workflow completed but reported failure")
            print("[X] Workflow completed with errors")
            return 1
        
    except ImportError as e:
        logger.error(f"Failed to import analysis agents: {e}")
        print(f"Error: Failed to import analysis agents")
        print("Make sure agents/analysis_agents.py is implemented")
        return 1
    
    except WorkflowError as e:
        logger.error(f"Workflow error: {e}")
        print()
        print("="*80)
        print("WORKFLOW ERROR")
        print("="*80)
        print(f"Stage: {e.step if hasattr(e, 'step') else 'unknown'}")
        print(f"Error: {e}")
        print("="*80)
        print()
        print("The workflow failed during execution. Check the logs for details.")
        
        # Provide helpful suggestions based on error
        if 'file not found' in str(e).lower():
            print("\nSuggestion: Verify the input file path is correct")
        elif 'data_loading' in str(e).lower():
            print("\nSuggestion: Check that the input file is readable and not empty")
        elif 'analysis' in str(e).lower():
            print("\nSuggestion: The data format may not be suitable for analysis")
        elif 'visualization' in str(e).lower():
            print("\nSuggestion: Try a different output format")
        
        return 1
    
    except KeyboardInterrupt:
        logger.info("\nWorkflow cancelled by user")
        print("\n\nWorkflow cancelled by user")
        print("Note: Partial results may not be saved")
        return 130
    
    except Exception as e:
        logger.error(f"Unexpected error during analysis: {e}", exc_info=True)
        print()
        print("="*80)
        print("UNEXPECTED ERROR")
        print("="*80)
        print(f"An unexpected error occurred: {e}")
        print("="*80)
        print()
        print("Please check the logs for more details.")
        
        if config.get('log_level') == 'DEBUG':
            import traceback
            print("\nFull traceback:")
            traceback.print_exc()
        
        return 1


def validate_file_readable(file_path: str) -> bool:
    """
    Validate that a file exists and is readable
    
    Args:
        file_path: Path to file to validate
        
    Returns:
        True if file is readable, False otherwise
    """
    try:
        with open(file_path, 'r') as f:
            f.read(1)  # Try to read one byte
        return True
    except Exception as e:
        logger.error(f"File validation failed for {file_path}: {e}")
        return False


def get_file_info(file_path: str) -> dict:
    """
    Get basic information about a file
    
    Args:
        file_path: Path to file
        
    Returns:
        Dictionary with file information
    """
    try:
        stat = os.stat(file_path)
        return {
            'size_bytes': stat.st_size,
            'exists': True,
            'readable': validate_file_readable(file_path)
        }
    except Exception as e:
        logger.error(f"Failed to get file info for {file_path}: {e}")
        return {
            'exists': False,
            'readable': False
        }
