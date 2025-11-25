"""
Collaborate command handler - Multi-agent coordination with cross-agent communication

This handler demonstrates:
- Multiple specialized agents working together
- Cross-agent communication and coordination
- Shared memory and state management
- Collaborative problem-solving workflows

The 'collaborate' command showcases AWS Strands multi-agent patterns
with four specialized agents collaborating on a task:
1. Research Agent: Gathers information and context
2. Planning Agent: Creates action plans based on research
3. Execution Agent: Implements the plan
4. Review Agent: Validates and provides feedback

Usage Examples:
    # Basic collaboration
    python cli.py collaborate --topic "AWS Lambda optimization" --goal "Reduce costs"
    
    # Collaboration with custom prompts
    python cli.py collaborate --topic "Microservices" --goal "Design architecture" --prompts prompts.json
    
    # Use specific model
    python cli.py --model us.anthropic.claude-sonnet-4-20250514-v1:0 collaborate --topic "CI/CD" --goal "Improve pipeline"
    
    # Verbose output to see agent interactions
    python cli.py --verbose collaborate --topic "Security" --goal "Audit system"

Key Features:
    - Four-agent collaboration: Research -> Plan -> Execute -> Review
    - Cross-agent communication and coordination
    - Shared memory across agents
    - Consensus building and validation
    - Comprehensive feedback loop

Requirements: 4.2, 4.3
"""

import argparse
from typing import Any
import sys
from pathlib import Path

# Import utilities
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger
from strands_errors import WorkflowError

logger = get_logger()


def handle_collaborate(args: argparse.Namespace, config: Any) -> int:
    """
    Handle the 'collaborate' command - Multi-agent coordination
    
    This command demonstrates AWS Strands multi-agent patterns where
    multiple specialized agents work together to solve a problem.
    
    The collaboration workflow consists of four stages:
    
    1. RESEARCH (ResearchAgent):
       - Understands the problem domain
       - Gathers relevant information and context
       - Identifies key considerations
       - Provides background for decision-making
    
    2. PLANNING (PlanningAgent):
       - Analyzes research findings
       - Creates structured action plan
       - Defines steps and priorities
       - Sets success criteria
    
    3. EXECUTION (ExecutionAgent):
       - Follows the action plan
       - Executes steps systematically
       - Tracks progress
       - Documents results
    
    4. REVIEW (ReviewAgent):
       - Reviews execution results
       - Validates against success criteria
       - Identifies gaps or issues
       - Provides recommendations for improvement
    
    Each agent communicates with others through shared memory,
    building on previous work to achieve the goal collaboratively.
    
    Args:
        args: Parsed command-line arguments containing:
            - topic: Topic to research and work on
            - goal: Goal to achieve through collaboration
            - prompts_file: Optional custom prompts file
        config: CLI configuration object
        
    Returns:
        Exit code (0 for success, non-zero for error)
        
    Examples:
        # Optimize AWS Lambda functions
        python cli.py collaborate \\
            --topic "AWS Lambda optimization strategies" \\
            --goal "Create a plan to reduce Lambda costs by 30%"
        
        # Design microservices architecture
        python cli.py collaborate \\
            --topic "Microservices architecture patterns" \\
            --goal "Design a scalable e-commerce system"
        
        # Security audit
        python cli.py collaborate \\
            --topic "Cloud security best practices" \\
            --goal "Audit and improve system security"
        
        # With custom agent prompts
        python cli.py collaborate \\
            --topic "CI/CD pipeline" \\
            --goal "Improve deployment speed" \\
            --prompts custom_prompts.json
    
    Output:
        The command displays:
        - Progress through each collaboration stage
        - Research findings
        - Action plan
        - Execution report
        - Review feedback
        - Collaboration statistics
    
    Error Handling:
        - Agent initialization failure: Clear error with agent name
        - Stage failure: Error with specific stage that failed
        - Communication error: Details about which agents failed to communicate
        - Partial results: Shows completed stages even if workflow fails
    """
    try:
        # Import the collaboration orchestrator
        from agents.collaboration_agents import CollaborationOrchestrator
        
        logger.info("Initializing collaboration workflow")
        
        # Validate inputs
        if not args.topic or not args.topic.strip():
            logger.error("Topic cannot be empty")
            print("Error: Topic is required and cannot be empty")
            return 1
        
        if not args.goal or not args.goal.strip():
            logger.error("Goal cannot be empty")
            print("Error: Goal is required and cannot be empty")
            return 1
        
        # Display collaboration information
        print("\n" + "="*80)
        print("COLLABORATION WORKFLOW")
        print("="*80)
        print(f"Topic: {args.topic}")
        print(f"Goal:  {args.goal}")
        print(f"Model: {config['default_model']}")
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
                print()
            except Exception as e:
                logger.warning(f"Failed to load custom prompts: {e}")
                print(f"Warning: Could not load prompts file, using defaults")
                print()
        
        # Create the orchestrator
        logger.info("Creating collaboration orchestrator with agents")
        orchestrator = CollaborationOrchestrator(
            model_id=config['default_model'],
            profile_name=config['aws_profile'],
            region=config['bedrock_region'],
            custom_prompts=custom_prompts
        )
        
        print("Collaboration Agents:")
        print("  1. Research Agent  - Gathering information and context")
        print("  2. Planning Agent  - Creating action plan")
        print("  3. Execution Agent - Implementing the plan")
        print("  4. Review Agent    - Validating results and providing feedback")
        print()
        
        # Execute the collaboration
        logger.info("Starting collaboration workflow")
        print("Executing collaboration workflow...")
        print("-"*80)
        
        result = orchestrator.execute_collaboration(
            topic=args.topic,
            goal=args.goal
        )
        
        print("-"*80)
        print()
        
        # Display results
        if result['success']:
            print("[OK] Collaboration completed successfully!")
            print()
            
            # Display research findings
            print("="*80)
            print("RESEARCH FINDINGS")
            print("="*80)
            research = result['results']['research']
            print(research['findings'])
            print()
            
            # Display action plan
            print("="*80)
            print("ACTION PLAN")
            print("="*80)
            planning = result['results']['planning']
            print(planning['plan'])
            print()
            
            # Display execution report
            print("="*80)
            print("EXECUTION REPORT")
            print("="*80)
            execution = result['results']['execution']
            print(execution['execution_report'])
            print()
            
            # Display review feedback
            print("="*80)
            print("REVIEW FEEDBACK")
            print("="*80)
            review = result['results']['review']
            print(review['review_report'])
            print("="*80)
            print()
            
            # Show collaboration statistics in verbose mode
            if config.get('log_level') == 'DEBUG':
                print("Collaboration Statistics:")
                print(f"  Total Duration: {result['workflow_metadata']['total_duration_seconds']}s")
                print()
                print("Agent Durations:")
                for stage_name, stage_data in result['results'].items():
                    if 'metadata' in stage_data:
                        duration = stage_data['metadata'].get('duration_seconds', 'N/A')
                        agent = stage_data['metadata'].get('agent', stage_name)
                        print(f"  {agent}: {duration}s")
                print()
            
            logger.info("Collaboration workflow completed successfully")
            return 0
        else:
            logger.error(f"Collaboration failed: {result.get('error', 'Unknown error')}")
            print("[X] Collaboration completed with errors")
            print()
            print(f"Error: {result.get('error', 'Unknown error')}")
            print()
            
            # Show partial results if available
            if result.get('results'):
                print("Partial results from completed stages:")
                for stage_name in result['results'].keys():
                    print(f"  [OK] {stage_name}")
                print()
            
            return 1
        
    except ImportError as e:
        logger.error(f"Failed to import collaboration agents: {e}")
        print(f"Error: Failed to import collaboration agents")
        print("Make sure agents/collaboration_agents.py is implemented")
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
        print("The collaboration workflow failed during execution.")
        
        # Provide helpful suggestions based on error
        if 'research' in str(e).lower():
            print("\nSuggestion: The topic may be too vague or complex")
            print("Try providing a more specific topic with clear scope")
        elif 'planning' in str(e).lower():
            print("\nSuggestion: The goal may not be achievable with available information")
            print("Try refining the goal to be more specific and measurable")
        elif 'execution' in str(e).lower():
            print("\nSuggestion: The plan may have unclear or conflicting steps")
            print("Try simplifying the goal or providing more context")
        elif 'review' in str(e).lower():
            print("\nSuggestion: The execution results may be incomplete")
            print("Check that all previous stages completed successfully")
        
        return 1
    
    except KeyboardInterrupt:
        logger.info("\nCollaboration cancelled by user")
        print("\n\nCollaboration cancelled by user")
        print("Note: Partial results are not saved")
        return 130
    
    except Exception as e:
        logger.error(f"Unexpected error during collaboration: {e}", exc_info=True)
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
