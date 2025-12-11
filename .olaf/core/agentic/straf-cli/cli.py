#!/usr/bin/env python3
"""
Strands CLI - A command-line interface demonstrating AWS Strands patterns

This CLI showcases nine different AWS Strands patterns:
1. 'analyze' - Multi-step workflow with subagents
2. 'collaborate' - Multi-agent coordination with cross-agent communication
3. 'multi-persona' - Multi-persona analysis of multi-repository solutions
4. 'team-design' - Conversational multi-agent design with peer-to-peer dialogue
5. 'jsdoc-gen' - Comprehensive JSDoc inline documentation generation
6. 'doc-external' - External documentation (MkDocs) generation
7. 'researcher' - Agent-driven research workflows
8. 'refactor' - Iterative code maintainability improvement
9. 'document-api' - Comprehensive API documentation generation with test/spec generation

Requirements: 4.1, 4.2
"""

import argparse
import sys
import json
import os
from pathlib import Path
from typing import Dict, Any, Optional

# Import unified execution tracker
try:
    sys.path.insert(0, str(Path(__file__).parent.parent / "common"))
    from execution_tracker import ExecutionTracker
except ImportError as e:
    print(f"Warning: Could not import ExecutionTracker: {e}", file=sys.stderr)
    ExecutionTracker = None

# Import error handling utilities
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from strands_errors import ConfigurationError
from strands_logging import setup_logging

# Import workspace utilities
from utils.workspace import get_workspace_work_dir

logger = setup_logging()


class CLIConfig:
    """Configuration manager for Strands CLI"""
    
    DEFAULT_CONFIG = {
        'aws_profile': 'bedrock',
        'bedrock_region': 'us-east-1',
        'default_model': 'us.anthropic.claude-sonnet-4-5-20250929-v1:0',  # Claude Sonnet 4.5 inference profile
        'memory_dir': None,  # Will be set dynamically using workspace utility
        'max_iterations': 10,
        'temperature': 0.7,
        'log_level': 'INFO'
    }
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize configuration from file or defaults
        
        Args:
            config_file: Path to JSON configuration file (optional)
        """
        self.config = self.DEFAULT_CONFIG.copy()
        
        # Load from config file if provided
        if config_file and os.path.exists(config_file):
            self._load_from_file(config_file)
        # Try to load from default location
        elif os.path.exists('strands_cli_config.json'):
            self._load_from_file('strands_cli_config.json')
        
        # Set memory_dir using workspace utility if not configured
        if self.config['memory_dir'] is None:
            self.config['memory_dir'] = str(get_workspace_work_dir('staging/straf/memory'))
        
        # Ensure memory directory exists
        os.makedirs(self.config['memory_dir'], exist_ok=True)
    
    def _load_from_file(self, config_file: str):
        """Load configuration from JSON file"""
        try:
            with open(config_file, 'r') as f:
                user_config = json.load(f)
                self.config.update(user_config)
            logger.info(f"Loaded configuration from {config_file}")
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"Invalid JSON in config file {config_file}: {e}")
        except Exception as e:
            raise ConfigurationError(f"Failed to load config file {config_file}: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self.config.get(key, default)
    
    def __getitem__(self, key: str) -> Any:
        """Allow dict-like access"""
        return self.config[key]


class StrandsCLI:
    """Main CLI application class"""
    
    def __init__(self):
        """Initialize the CLI application"""
        self.parser = self._create_parser()
        self.config = None
    
    def _create_parser(self) -> argparse.ArgumentParser:
        """
        Create and configure the argument parser
        
        Returns:
            Configured ArgumentParser instance
        """
        parser = argparse.ArgumentParser(
            prog='strands-cli',
            description='AWS Strands CLI - Demonstrating multi-agent patterns',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  # Ask a question using the think tool
  python cli.py ask "What are AWS Lambda best practices?"
  
  # Analyze a data file with workflow and subagents
  python cli.py analyze --file data.csv --output report.txt
  
  # Collaborate with multiple agents on a task
  python cli.py collaborate --topic "AWS Lambda optimization" --goal "Reduce costs by 30%"
  
  # Generate documentation for a codebase
  python cli.py document --repo ./my-project --output docs/developer.md
  
  # Generate truth-based documentation with source attribution
  python cli.py code-doc --repo ./my-project --output docs/code-doc.md
  
  # Generate comprehensive API documentation with tests and specifications
  python cli.py document-api --repo ./my-api --output ./api-docs

For more information, see the README.md file.
            """
        )
        
        # Global options
        parser.add_argument(
            '--config',
            type=str,
            help='Path to configuration file (JSON format)',
            metavar='FILE'
        )
        parser.add_argument(
            '--profile',
            type=str,
            help='AWS profile name to use (default: bedrock)',
            metavar='PROFILE'
        )
        parser.add_argument(
            '--region',
            type=str,
            help='AWS region for Bedrock (default: us-east-1)',
            metavar='REGION'
        )
        parser.add_argument(
            '--model',
            type=str,
            help='Bedrock model ID to use',
            metavar='MODEL_ID'
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Enable verbose logging'
        )
        
        # Create subparsers for commands
        subparsers = parser.add_subparsers(
            dest='command',
            help='Available commands',
            required=True
        )
        
        # 'analyze' command - Multi-step workflow with subagents
        analyze_parser = subparsers.add_parser(
            'analyze',
            help='Analyze data using workflow and subagents',
            description='Multi-step analysis workflow with specialized subagents'
        )
        analyze_parser.add_argument(
            '--file',
            type=str,
            required=True,
            help='Input file to analyze',
            metavar='FILE'
        )
        analyze_parser.add_argument(
            '--output',
            type=str,
            default='analysis_report.txt',
            help='Output file for analysis report (default: analysis_report.txt)',
            metavar='FILE'
        )
        analyze_parser.add_argument(
            '--format',
            type=str,
            choices=['text', 'json', 'html'],
            default='text',
            help='Output format (default: text)'
        )
        analyze_parser.add_argument(
            '--prompts-file',
            type=str,
            help='JSON file with custom prompts for agents (optional)',
            metavar='FILE'
        )
        
        # 'collaborate' command - Multi-agent coordination
        collaborate_parser = subparsers.add_parser(
            'collaborate',
            help='Collaborate with multiple agents on a task',
            description='Multi-agent system with cross-agent communication and consensus building'
        )
        collaborate_parser.add_argument(
            '--topic',
            type=str,
            required=True,
            help='Topic to research and work on',
            metavar='TEXT'
        )
        collaborate_parser.add_argument(
            '--goal',
            type=str,
            required=True,
            help='Goal to achieve through collaboration',
            metavar='TEXT'
        )
        collaborate_parser.add_argument(
            '--prompts-file',
            type=str,
            help='JSON file with custom prompts for agents (optional)',
            metavar='FILE'
        )
        
        # 'multi-persona' command - Multi-persona analysis of multi-repo solutions
        multi_persona_parser = subparsers.add_parser(
            'multi-persona',
            help='Analyze solution from multiple personas (developer, tester, architect, business, devops)',
            description='Comprehensive multi-persona analysis with per-repo and solution-level insights'
        )
        multi_persona_parser.add_argument(
            '--solution',
            type=str,
            required=True,
            help='Path to solution directory containing multiple repositories',
            metavar='PATH'
        )
        multi_persona_parser.add_argument(
            '--output',
            type=str,
            default='MULTI_PERSONA_ANALYSIS.md',
            help='Output file for analysis (default: MULTI_PERSONA_ANALYSIS.md)',
            metavar='FILE'
        )
        multi_persona_parser.add_argument(
            '--prompts-file',
            type=str,
            help='JSON file with custom prompts for personas (optional)',
            metavar='FILE'
        )
        
        # 'team-design' command - Conversational multi-agent design
        team_design_parser = subparsers.add_parser(
            'team-design',
            help='Design solution through team conversation',
            description='Multi-agent team conversation with true peer-to-peer dialogue'
        )
        team_design_parser.add_argument(
            '--request',
            type=str,
            required=True,
            help='Change request or feature description',
            metavar='TEXT'
        )
        team_design_parser.add_argument(
            '--codebase',
            type=str,
            help='Path to codebase for analysis (optional)',
            metavar='PATH'
        )
        team_design_parser.add_argument(
            '--output',
            type=str,
            help='Output file for conversation transcript (optional)',
            metavar='FILE'
        )
        
        # 'jsdoc-gen' command - JSDoc inline documentation generation
        jsdoc_parser = subparsers.add_parser(
            'jsdoc-gen',
            help='Generate comprehensive JSDoc comments for source files',
            description='Generates inline JSDoc documentation matching commit-d02da43 quality'
        )
        jsdoc_parser.add_argument(
            '--repo',
            type=str,
            required=True,
            help='Path to repository',
            metavar='PATH'
        )
        jsdoc_parser.add_argument(
            '--output',
            type=str,
            default=None,
            help='Output directory for documented files (default: modify files in-place in repo)',
            metavar='DIR'
        )
        jsdoc_parser.add_argument(
            '--no-branch',
            action='store_true',
            help='Skip git branch creation'
        )
        jsdoc_parser.add_argument(
            '--max-files',
            type=int,
            default=10000,
            help='Maximum number of files to process (default: 10000)',
            metavar='N'
        )
        jsdoc_parser.add_argument(
            '--no-resume',
            action='store_true',
            help='Start fresh (ignore previous progress)'
        )
        
        # 'doc-external' command - External documentation generation
        doc_external_parser = subparsers.add_parser(
            'doc-external',
            help='Generate external documentation (MkDocs)',
            description='Generates index.md, architecture.md, control-flow.md, use-cases.md, mkdocs.yml'
        )
        doc_external_parser.add_argument(
            '--root',
            type=str,
            required=True,
            help='Root folder path for analysis',
            metavar='PATH'
        )
        doc_external_parser.add_argument(
            '--output',
            type=str,
            default='./docs',
            help='Output directory for documentation (default: ./docs)',
            metavar='DIR'
        )
        doc_external_parser.add_argument(
            '--use-cases',
            type=str,
            default=None,
            help='Path to use-cases-config.json for guided use case discovery (optional)',
            metavar='FILE'
        )
        doc_external_parser.add_argument(
            '--no-branch',
            action='store_true',
            help='Skip git branch creation'
        )
        doc_external_parser.add_argument(
            '--replace-all',
            action='store_true',
            help='Replace all existing documentation files (default: skip existing files)'
        )
        
        # 'web-research' command - Autonomous web research with Strands agents
        web_research_parser = subparsers.add_parser(
            'web-research',
            help='Conduct autonomous web research on a topic',
            description='Web research using Strands agents with content fetching and analysis'
        )
        web_research_parser.add_argument(
            '--subject',
            type=str,
            required=True,
            help='Research subject/topic',
            metavar='TEXT'
        )
        web_research_parser.add_argument(
            '--urls',
            type=str,
            action='append',
            required=True,
            help='URLs to research (can specify multiple times)',
            metavar='URL'
        )
        web_research_parser.add_argument(
            '--output',
            type=str,
            default='web_research_report.md',
            help='Output file for research report (default: web_research_report.md)',
            metavar='FILE'
        )
        web_research_parser.add_argument(
            '--max-links',
            type=int,
            default=5,
            help='Maximum related links to extract per page (default: 5)',
            metavar='N'
        )
        
        # 'researcher' command - Real agent-driven research workflows
        researcher_parser = subparsers.add_parser(
            'researcher',
            help='Agent-driven research with quick or deep modes',
            description='Execute research workflows: --quick for fast summarization, --deep for comprehensive analysis'
        )
        researcher_parser.add_argument(
            '--topic',
            type=str,
            required=True,
            help='Research topic or question',
            metavar='TEXT'
        )
        researcher_parser.add_argument(
            '--quick',
            action='store_true',
            help='Quick mode: understand demand → search URLs → fetch → summarize'
        )
        researcher_parser.add_argument(
            '--deep',
            action='store_true',
            help='Deep mode: understand → plan → parallelize chapters → polish → publish (default)'
        )
        researcher_parser.add_argument(
            '--scope',
            type=str,
            help='Research scope boundaries',
            metavar='TEXT'
        )
        researcher_parser.add_argument(
            '--outcomes',
            type=str,
            help='Expected deliverables and target audience',
            metavar='TEXT'
        )
        researcher_parser.add_argument(
            '--output',
            type=str,
            help='Output file for research results (optional)',
            metavar='FILE'
        )
        
        # 'document-api' command - Comprehensive API documentation generation
        document_api_parser = subparsers.add_parser(
            'document-api',
            help='Generate comprehensive API documentation from code',
            description='Discover, analyze, and document REST/SOAP/GraphQL APIs across multiple languages'
        )
        document_api_parser.add_argument(
            '--repo',
            type=str,
            required=True,
            help='Repository path to analyze for API endpoints',
            metavar='PATH'
        )
        document_api_parser.add_argument(
            '--output',
            type=str,
            required=True,
            help='Output folder for generated documentation, tests, and specifications',
            metavar='DIR'
        )
        document_api_parser.add_argument(
            '--doc-folder',
            type=str,
            help='Optional: Existing documentation folder for cross-reference',
            metavar='PATH'
        )
        document_api_parser.add_argument(
            '--spec-folder',
            type=str,
            help='Optional: Existing specification folder (Swagger/WSDL) for cross-reference',
            metavar='PATH'
        )
        document_api_parser.add_argument(
            '--test-folder',
            type=str,
            help='Optional: Existing test folder (Postman/SoapUI) for cross-reference',
            metavar='PATH'
        )
        document_api_parser.add_argument(
            '--limit',
            type=int,
            help='Optional: Limit the number of endpoints to process (for testing)',
            metavar='N'
        )
        document_api_parser.add_argument(
            '--generate',
            type=str,
            nargs='+',
            choices=['docs', 'tests', 'specs', 'data', 'all'],
            default=['all'],
            help='Select what to generate: docs (documentation), tests (Postman/SoapUI), specs (OpenAPI/WSDL), data (test data CSV), all (default)',
            metavar='TYPE'
        )
        
        # 'refactor-hotspots' command - Automated code hotspot refactoring
        refactor_hotspots_parser = subparsers.add_parser(
            'refactor-hotspots',
            help='Identify and refactor code hotspots using LSP and LLM agents',
            description='Analyze code hotspots and apply standards-based refactorings'
        )
        refactor_hotspots_parser.add_argument(
            '--repo-path',
            type=str,
            default='.',
            help='Path to repository to analyze (default: current directory)',
            metavar='PATH'
        )
        refactor_hotspots_parser.add_argument(
            '--standards',
            type=str,
            help='Path to coding standards file (default: .olaf/data/practices/standards/universal-coding-standards.md)',
            metavar='PATH'
        )
        refactor_hotspots_parser.add_argument(
            '--languages',
            type=str,
            default='java,python,javascript,typescript,cpp,go,csharp',
            help='Languages to analyze (comma-separated, default: all supported)',
            metavar='LANGS'
        )
        refactor_hotspots_parser.add_argument(
            '--top',
            type=int,
            default=10,
            help='Number of top hotspots to refactor (default: 10)',
            metavar='N'
        )
        refactor_hotspots_parser.add_argument(
            '--months-back',
            type=int,
            default=6,
            help='Git history months for hotspot detection (default: 6)',
            metavar='N'
        )
        refactor_hotspots_parser.add_argument(
            '--max-tokens',
            type=int,
            default=8192,
            help='Max tokens per LLM call (default: 8192)',
            metavar='N'
        )
        refactor_hotspots_parser.add_argument(
            '--temperature',
            type=float,
            default=0.1,
            help='LLM temperature (default: 0.1 for consistency)',
            metavar='FLOAT'
        )
        refactor_hotspots_parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show recommendations without applying (overrides --auto-refactor)'
        )
        refactor_hotspots_parser.add_argument(
            '--auto-commit',
            action='store_true',
            default=True,
            help='Auto-commit each successful refactoring (default: true)'
        )
        refactor_hotspots_parser.add_argument(
            '--no-auto-commit',
            action='store_false',
            dest='auto_commit',
            help='Disable auto-commit'
        )
        refactor_hotspots_parser.add_argument(
            '--auto-refactor',
            action='store_true',
            help='Auto-apply complexity/size reducing refactorings (default: false, report only)'
        )
        refactor_hotspots_parser.add_argument(
            '--output',
            type=str,
            default='.olaf/work/refactoring',
            help='Output directory for reports (default: .olaf/work/refactoring)',
            metavar='DIR'
        )
        
        return parser
    
    def _load_config(self, args: argparse.Namespace) -> CLIConfig:
        """
        Load configuration from file and command-line arguments
        
        Args:
            args: Parsed command-line arguments
            
        Returns:
            CLIConfig instance
        """
        # Load base configuration
        config = CLIConfig(args.config if hasattr(args, 'config') else None)
        
        # Override with command-line arguments
        if hasattr(args, 'profile') and args.profile:
            config.config['aws_profile'] = args.profile
        if hasattr(args, 'region') and args.region:
            config.config['bedrock_region'] = args.region
        if hasattr(args, 'model') and args.model:
            config.config['default_model'] = args.model
        if hasattr(args, 'verbose') and args.verbose:
            config.config['log_level'] = 'DEBUG'
        
        return config
    
    def _route_command(self, args: argparse.Namespace) -> int:
        """
        Route command to appropriate handler
        
        Args:
            args: Parsed command-line arguments
            
        Returns:
            Exit code (0 for success, non-zero for error)
        """
        try:
            # Import only the handler we need
            if args.command == 'analyze':
                from commands.analyze_handler import handle_analyze
                return handle_analyze(args, self.config)
            elif args.command == 'collaborate':
                from commands.collaborate_handler import handle_collaborate
                return handle_collaborate(args, self.config)
            elif args.command == 'multi-persona':
                from commands.multi_persona_handler import handle_multi_persona
                return handle_multi_persona(args, self.config)
            elif args.command == 'team-design':
                from commands.team_design_handler import handle_team_design
                return handle_team_design(args, self.config)
            elif args.command == 'jsdoc-gen':
                from commands.jsdoc_gen_handler import handle_jsdoc_gen
                return handle_jsdoc_gen(args, self.config)
            elif args.command == 'doc-external':
                from commands.doc_external_handler import handle_doc_external
                return handle_doc_external(args, self.config)
            elif args.command == 'web-research':
                from commands.web_research_handler import handle_web_research
                return handle_web_research(args, self.config)
            elif args.command == 'researcher':
                from commands.researcher_handler import handle_researcher
                return handle_researcher(args, self.config)
            elif args.command == 'document-api':
                from commands.document_api_handler import handle_document_api
                return handle_document_api(args, self.config)
            elif args.command == 'refactor-hotspots':
                from commands.refactor_hotspots_handler import handle_refactor_hotspots
                return handle_refactor_hotspots(args, self.config)
            else:
                logger.error(f"Unknown command: {args.command}")
                return 1
                
        except ImportError as e:
            logger.error(f"Failed to import command handler: {e}")
            logger.error("Make sure all command handlers are implemented")
            return 1
        except Exception as e:
            logger.error(f"Command execution failed: {e}", exc_info=True)
            return 1
    
    def run(self, argv: Optional[list] = None) -> int:
        """
        Main entry point for CLI execution
        
        Args:
            argv: Command-line arguments (defaults to sys.argv[1:])
            
        Returns:
            Exit code (0 for success, non-zero for error)
        """
        tracker = None
        
        try:
            # Parse arguments
            args = self.parser.parse_args(argv)
            
            # Create execution tracker
            if ExecutionTracker:
                try:
                    tracker = ExecutionTracker(
                        execution_type="straf-cli",
                        skill_or_command=args.command,
                        parameters=vars(args)
                    )
                    logger.info(f"Execution tracking enabled: {tracker.lock_file}")
                except Exception as e:
                    logger.warning(f"Could not create tracker: {e}")
            
            # Load configuration
            self.config = self._load_config(args)
            
            # Update log level if verbose
            if self.config.get('log_level') == 'DEBUG':
                logger.setLevel('DEBUG')
                logger.debug("Verbose logging enabled")
            
            logger.info(f"Executing command: {args.command}")
            logger.debug(f"Arguments: {args}")
            
            # Route to command handler
            exit_code = self._route_command(args)
            
            # Mark execution as complete or failed
            if tracker:
                if exit_code == 0:
                    tracker.mark_complete()
                else:
                    tracker.mark_failed(f"Exit code: {exit_code}")
            
            return exit_code
            
        except ConfigurationError as e:
            if tracker:
                tracker.mark_failed(f"Configuration error: {e}")
            logger.error(f"Configuration error: {e}")
            return 1
        except KeyboardInterrupt:
            if tracker:
                tracker.mark_failed("Cancelled by user")
            logger.info("\nOperation cancelled by user")
            return 130
        except Exception as e:
            if tracker:
                tracker.mark_failed(str(e))
            logger.error(f"Unexpected error: {e}", exc_info=True)
            return 1


def main():
    """Main entry point"""
    cli = StrandsCLI()
    exit_code = cli.run()
    
    # Force exit to prevent hanging on background threads
    import os
    os._exit(exit_code)


if __name__ == '__main__':
    main()
