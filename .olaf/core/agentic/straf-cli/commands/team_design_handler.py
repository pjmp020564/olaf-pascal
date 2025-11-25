"""
Team Design command handler - Conversational multi-agent design process

This handler demonstrates:
- True peer-to-peer agent conversations
- Multi-round discussions and debates
- Consensus building through dialogue
- Realistic software team collaboration

The 'team-design' command simulates a real software team working together
to design a solution for a change request, with agents actually talking
to each other, challenging ideas, and iterating to consensus.

Usage Examples:
    # Basic team design
    python cli.py team-design --request "Add user authentication" --codebase ./my-app
    
    # Without codebase analysis
    python cli.py team-design --request "Implement email notifications"
    
    # Save conversation transcript
    python cli.py team-design --request "Add payment processing" --output design.md

Key Features:
    - 11 specialized agents with different roles
    - Multi-phase conversation workflow
    - Agents ask questions and challenge each other
    - Multiple rounds of discussion
    - Consensus building
    - Detailed implementation plan with specialist feedback

Requirements: Advanced multi-agent patterns
"""

import argparse
from typing import Any
import sys
from pathlib import Path

# Import utilities
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger
from strands_errors import WorkflowError
from utils import OutputFormatter, print_usage_summary, reset_global_tracker

logger = get_logger()
formatter = OutputFormatter()


def handle_team_design(args: argparse.Namespace, config: Any) -> int:
    """
    Handle the 'team-design' command - Conversational multi-agent design
    
    This command demonstrates advanced AWS Strands patterns where multiple
    specialized agents engage in realistic conversations to design a solution.
    
    The workflow consists of six phases:
    
    1. PROJECT INITIATION (Project Lead):
       - Understands the change request
       - Identifies key questions
       - Assigns initial work
    
    2. REQUIREMENTS & TECHNICAL ANALYSIS (Analyst <-> Tech Specialist):
       - Business Analyst asks questions about requirements
       - Tech Specialist analyzes technical feasibility
       - Multiple rounds of back-and-forth discussion
       - Challenge assumptions and clarify needs
    
    3. SOLUTION PROPOSALS (Tech Specialist):
       - Proposes 2-3 technical solutions
       - Explains pros, cons, and trade-offs
    
    4. LEADERSHIP EVALUATION (Team Lead <-> Project Lead):
       - Team Lead evaluates technical merit
       - Project Lead considers business value
       - Discussion to choose best approach
    
    5. IMPLEMENTATION PLANNING (Planner):
       - Creates detailed implementation plan
       - Breaks down into specific tasks
       - Identifies files, changes, tests, docs
    
    6. SPECIALIST FEEDBACK (6 specialists):
       - Frontend, API, Database, Tester, Writer, DevOps
       - Each provides feedback from their perspective
       - Identifies concerns and suggestions
       - Iterates until consensus
    
    Args:
        args: Parsed command-line arguments containing:
            - request: Change request description
            - codebase: Optional path to codebase
            - output: Optional output file for conversation transcript
        config: CLI configuration object
        
    Returns:
        Exit code (0 for success, non-zero for error)
        
    Examples:
        # Design authentication feature
        python cli.py team-design \\
            --request "Add JWT-based user authentication with role-based access control" \\
            --codebase ./my-app
        
        # Design notification system
        python cli.py team-design \\
            --request "Implement real-time email and SMS notifications for order updates"
        
        # Save conversation to file
        python cli.py team-design \\
            --request "Add payment processing with Stripe" \\
            --output payment-design.md
    
    Output:
        The command displays:
        - Real-time conversation between agents
        - Questions, responses, and debates
        - Solution proposals and evaluations
        - Detailed implementation plan
        - Specialist feedback
        - Conversation statistics
    """
    try:
        # Import the team conversation orchestrator
        from agents.team_conversation_agents import TeamConversationOrchestrator
        
        logger.info("Initializing team design conversation")
        
        # Validate inputs
        if not args.request or not args.request.strip():
            logger.error("Request cannot be empty")
            print("Error: Change request is required and cannot be empty")
            return 1
        
        # Display header
        formatter.print_header("TEAM DESIGN CONVERSATION", level=1)
        print(f"Request: {args.request}")
        if hasattr(args, 'codebase') and args.codebase:
            print(f"Codebase: {args.codebase}")
        print(f"Model: {config['default_model']}")
        print()
        
        print("Team Members:")
        print("  Leadership:")
        print("    * Project Lead")
        print("    * Team Lead")
        print("  Analysis:")
        print("    * Business Analyst")
        print("    * Tech Specialist")
        print("  Planning:")
        print("    * Planner")
        print("  Implementation:")
        print("    * Frontend Developer")
        print("    * API Developer")
        print("    * Database Specialist")
        print("    * Tester")
        print("    * Technical Writer")
        print("    * DevOps Engineer")
        print()
        
        # Reset token tracker for this command
        reset_global_tracker()
        
        # Create the orchestrator
        logger.info("Creating team conversation orchestrator")
        orchestrator = TeamConversationOrchestrator(
            model_id=config['default_model'],
            profile_name=config['aws_profile'],
            region=config['bedrock_region']
        )
        
        # Determine output file (required)
        output_file = args.output if hasattr(args, 'output') and args.output else 'team_design_output.md'
        
        print("Starting team conversation...")
        print("(This will take several minutes as agents discuss the request)")
        print(f"Output will be saved to: {output_file}")
        print()
        print("Progress:")
        
        # Execute the team design conversation (quiet mode - only show progress)
        logger.info("Starting team design conversation")
        result = orchestrator.execute_team_design(
            request=args.request,
            codebase_path=args.codebase if hasattr(args, 'codebase') else None,
            quiet=True  # Suppress verbose output, only show progress
        )
        
        # Display results
        if result['success']:
            print("\n" + "="*80)
            print("[OK] CONVERSATION COMPLETE")
            print("="*80)
            
            # Show brief summary
            print(f"\nRequest: {result['request'][:100]}...")
            print(f"Solutions Proposed: {len(result['solutions'])}")
            print(f"Messages Exchanged: {result['metadata']['message_count']}")
            print(f"Duration: {formatter.format_duration(result['metadata']['duration_seconds'])}")
            
            # Save conversation and proposal to file (always)
            print(f"\nSaving design to file: {output_file}...", flush=True)
            try:
                with open(output_file, 'w', encoding='utf-8') as f:
                        print("  Writing header...", flush=True)
                        f.write("# Team Design Conversation\n\n")
                        f.write(f"**Request:** {result['request']}\n\n")
                        f.write(f"**Date:** {result['metadata']['timestamp']}\n\n")
                        print("  Writing conversation transcript...", flush=True)
                        f.write("## Conversation Transcript\n\n")
                        f.write(result['conversation'].format_for_display())
                        print("  Writing implementation plan...", flush=True)
                        f.write("\n\n## Implementation Plan\n\n")
                        f.write(result['implementation_plan']['plan'])
                        f.write("\n\n## Specialist Feedback\n\n")
                        for feedback in result['specialist_feedback']:
                            f.write(f"\n### {feedback['specialist']}\n\n")
                            f.write(feedback['feedback'])
                            f.write("\n\n")
                        
                        # Add final proposal
                        if 'final_proposal' in result:
                            f.write("\n\n## FINAL DETAILED PROPOSAL\n\n")
                            f.write(result['final_proposal']['proposal_text'])
                            f.write("\n\n### Task Breakdown\n\n")
                            for i, task in enumerate(result['final_proposal']['tasks'], 1):
                                f.write(f"\n#### Task {i}\n\n")
                                f.write(f"**Description:** {task['description']}\n\n")
                                if task['files']:
                                    f.write(f"**Files:** {', '.join(task['files'])}\n\n")
                                if task['tests']:
                                    f.write(f"**Tests:** {', '.join(task['tests'])}\n\n")
                                if task['docs']:
                                    f.write(f"**Documentation:** {', '.join(task['docs'])}\n\n")
                
                print("\n" + "="*80, flush=True)
                print(f"[OK] DESIGN SAVED TO: {output_file}", flush=True)
                print("="*80, flush=True)
                print(f"Full conversation and proposal saved to: {output_file}", flush=True)
                print()
                print("📖 How to use this output:")
                print("   - For humans: Read conversation for context, follow task breakdown")
                print("   - For AI: Parse structured tasks for automated implementation")
                print("   - For PM tools: Import tasks into Jira/GitHub Issues")
                print()
                print("   See TEAM_DESIGN_OUTPUT_GUIDE.md for detailed usage patterns")
                print("="*80, flush=True)
                logger.info(f"Conversation saved to {output_file}")
            except Exception as e:
                logger.error(f"Failed to save conversation: {e}", exc_info=True)
                print(f"\n[X] ERROR: Could not save conversation to file: {e}")
                import traceback
                traceback.print_exc()
                return 1
            
            # Print token usage summary
            print()
            try:
                print_usage_summary(show_breakdown=True)
            except Exception as e:
                logger.error(f"Failed to print usage summary: {e}", exc_info=True)
                print(f"Warning: Could not display token usage summary: {e}")
            
            logger.info("Team design conversation completed successfully")
            return 0
        else:
            logger.error(f"Team design failed: {result.get('error', 'Unknown error')}")
            formatter.print_header("CONVERSATION FAILED", level=1)
            print(f"\nError: {result.get('error', 'Unknown error')}")
            
            # Show partial conversation if available
            if result.get('conversation'):
                print("\nPartial conversation:")
                print(result['conversation'].format_for_display())
            
            return 1
        
    except ImportError as e:
        logger.error(f"Failed to import team conversation agents: {e}")
        print(f"Error: Failed to import team conversation agents")
        print("Make sure agents/team_conversation_agents.py is implemented")
        return 1
    
    except WorkflowError as e:
        logger.error(f"Workflow error: {e}")
        formatter.print_header("WORKFLOW ERROR", level=1)
        print(f"\nThe team conversation failed during execution.")
        print(f"Error: {e}")
        return 1
    
    except KeyboardInterrupt:
        logger.info("\nTeam conversation cancelled by user")
        print("\n\nConversation cancelled by user")
        return 130
    
    except Exception as e:
        logger.error(f"Unexpected error during team conversation: {e}", exc_info=True)
        formatter.print_header("UNEXPECTED ERROR", level=1)
        print(f"\nAn unexpected error occurred: {e}")
        
        if config.get('log_level') == 'DEBUG':
            import traceback
            print("\nFull traceback:")
            traceback.print_exc()
        
        return 1
