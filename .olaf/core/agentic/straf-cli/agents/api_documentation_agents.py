"""
API Documentation Agents - Multi-stage workflow for comprehensive API documentation

This module implements a production-ready API documentation generation system
using AWS Strands patterns with specialized agents:

1. DiscoveryAgent: Scans repository using tree-sitter for API endpoint discovery
2. AnalysisAgent: Deep code analysis per endpoint (uses think tool)
3. DocumentationAgent: Generates/updates Markdown documentation
4. TestGenerationAgent: Creates Postman/SoapUI/GraphQL test suites
5. SpecificationAgent: Generates OpenAPI/WSDL/GraphQL schemas
6. TestDataAgent: Creates CSV files with sample test data
7. ReportAgent: Consolidates results and tracks tokens

The orchestrator coordinates these agents in a three-stage workflow:
- Stage 1: Discovery (Python + tree-sitter)
- Stage 2: Parallel Analysis & Generation (Strands agents with workflow tool)
- Stage 3: Save & Report (Python)

Requirements: boto3, strands, tree-sitter, pyyaml
"""

import sys
from pathlib import Path
import os
import json
import re
from typing import Dict, Any, List, Optional
from datetime import datetime
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import boto3

# Add code-mapper to path
code_mapper_path = Path(__file__).parent.parent.parent.parent / 'core' / 'scripts' / 'code-mapper'
if code_mapper_path.exists():
    sys.path.insert(0, str(code_mapper_path))

try:
    from mapper import CodeMapper
    from config import MapperConfig
    from parser import TreeSitterParser, FileMap
    CODE_MAPPER_AVAILABLE = True
except ImportError:
    CODE_MAPPER_AVAILABLE = False
    print("Warning: code-mapper not available, using fallback method")

# Import utilities
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger

# Import SOAP-specific prompts
try:
    from templates.soap_prompts import (
        SOAP_ANALYSIS_SYSTEM_PROMPT,
        SOAP_ANALYSIS_USER_PROMPT_TEMPLATE,
        SOAP_TEST_DATA_SYSTEM_PROMPT,
        SOAP_TEST_DATA_USER_PROMPT_TEMPLATE
    )
    SOAP_PROMPTS_AVAILABLE = True
except ImportError:
    SOAP_PROMPTS_AVAILABLE = False
    logger = get_logger()
    logger.warning("SOAP prompts not available, using generic prompts")

# Import GraphQL-specific prompts
try:
    from templates.graphql_prompts import (
        GRAPHQL_ANALYSIS_SYSTEM_PROMPT,
        GRAPHQL_ANALYSIS_USER_PROMPT_TEMPLATE,
        GRAPHQL_TEST_DATA_SYSTEM_PROMPT,
        GRAPHQL_TEST_DATA_USER_PROMPT_TEMPLATE
    )
    GRAPHQL_PROMPTS_AVAILABLE = True
except ImportError:
    GRAPHQL_PROMPTS_AVAILABLE = False
    if 'logger' not in locals():
        logger = get_logger()
    logger.warning("GraphQL prompts not available, using generic prompts")
from strands_errors import WorkflowError

# Import API parser utilities
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.api_parser import APIParser, APIEndpoint
from utils.token_tracker import TokenTracker

logger = get_logger()


class APIDocumentationOrchestrator:
    """
    Orchestrates the API documentation generation workflow
    
    This class manages the three-stage process:
    1. Discovery: Scan repository for APIs using tree-sitter
    2. Analysis & Generation: Parallel agentic processing
    3. Save & Report: Write artifacts and generate final report
    
    Attributes:
        model_id: Bedrock model ID for agents
        profile_name: AWS profile name
        region: AWS region
        memory_dir: Directory for agent memory storage
    """
    
    def __init__(
        self,
        model_id: str,
        profile_name: str,
        region: str,
        memory_dir: Optional[str] = None
    ):
        """
        Initialize the orchestrator
        
        Args:
            model_id: Bedrock model ID
            profile_name: AWS profile name
            region: AWS region
            memory_dir: Memory directory for agents
        """
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        self.memory_dir = memory_dir
        self.repo_path = None  # Will be set during execute_workflow
        
        # Initialize API parser
        self.api_parser = APIParser()
        
        # Initialize Bedrock client using boto3.Session (same pattern as comprehensive_doc_agents)
        session = boto3.Session(profile_name=profile_name, region_name=region)
        self.bedrock_client = session.client('bedrock-runtime')
        self.token_tracker = TokenTracker()
        
        # Tracking
        self.start_time = None
        self.token_usage = {
            'input': 0,
            'output': 0,
            'total': 0
        }
        
        logger.info("API Documentation Orchestrator initialized")
    
    def execute_workflow(
        self,
        repo_path: str,
        output_folder: str,
        doc_folder: Optional[str] = None,
        spec_folder: Optional[str] = None,
        test_folder: Optional[str] = None,
        limit: Optional[int] = None,
        generate: Optional[Dict[str, bool]] = None,
        verbose: bool = False
    ) -> Dict[str, Any]:
        """
        Execute the complete API documentation workflow
        
        Args:
            repo_path: Path to repository to analyze
            output_folder: Path to output folder for generated files
            doc_folder: Optional path to existing documentation
            spec_folder: Optional path to existing specifications
            test_folder: Optional path to existing tests
            limit: Optional limit on number of endpoints to process
            generate: Dict specifying what to generate: {'docs': bool, 'tests': bool, 'specs': bool, 'data': bool}
            verbose: Enable verbose logging
            
        Returns:
            Dictionary with workflow results
        """
        self.start_time = time.time()
        self.repo_path = repo_path  # Store for relative path calculations
        
        # Default to generating everything
        if generate is None:
            generate = {'docs': True, 'tests': True, 'specs': True, 'data': True}
        
        self.generate_options = generate
        
        try:
            # Stage 1: Discovery & Inventory
            logger.info("=== STAGE 1: DISCOVERY & INVENTORY ===")
            print("\n[Stage 1/3] Discovery & Inventory")
            print("-" * 80)
            
            discovery_result = self._stage1_discovery(
                repo_path, doc_folder, spec_folder, test_folder, verbose
            )
            
            if not discovery_result['apis']:
                logger.warning("No APIs discovered in repository")
                print("\n[!] No APIs found in repository")
                print(f"Searched in: {repo_path}")
                print("Supported languages: Java, Python, Go, C#, C/C++")
                return {
                    'success': False,
                    'error': 'No APIs discovered',
                    'discovery': discovery_result
                }
            
            # Apply limit if specified
            apis_to_process = discovery_result['apis']
            if limit and limit > 0:
                apis_to_process = apis_to_process[:limit]
                print(f"[LIMIT] Processing {len(apis_to_process)} of {len(discovery_result['apis'])} endpoints")
            else:
                print(f"[OK] Discovered {len(discovery_result['apis'])} API endpoints")
            print()
            
            # Stage 2: Analysis & Generation
            logger.info("=== STAGE 2: ANALYSIS & GENERATION ===")
            print("[Stage 2/3] Analysis & Generation")
            print("-" * 80)
            
            generation_result = self._stage2_analysis_generation(
                apis_to_process, verbose
            )
            
            print(f"[OK] Generated documentation for {generation_result['documented']} endpoints")
            print()
            
            # Stage 3: Save & Report
            logger.info("=== STAGE 3: SAVE & REPORT ===")
            print("[Stage 3/3] Save & Report")
            print("-" * 80)
            
            save_result = self._stage3_save_report(
                apis_to_process, discovery_result, generation_result, output_folder, verbose
            )
            
            print(f"[OK] Saved {len(save_result['output_files'])} files")
            print()
            
            # Calculate execution time
            execution_time = time.time() - self.start_time
            
            # Build final result
            return {
                'success': True,
                'discovery': {
                    'total_apis': len(discovery_result['apis']),
                    'by_type': discovery_result['by_type'],
                    'by_language': discovery_result['by_language']
                },
                'generation': {
                    'documented': generation_result['documented'],
                    'tests_generated': generation_result['tests_generated'],
                    'specs_generated': generation_result['specs_generated'],
                    'test_data_files': generation_result['test_data_files']
                },
                'output_files': save_result['output_files'],
                'token_usage': self.token_usage,
                'execution_time': execution_time
            }
            
        except Exception as e:
            logger.error(f"Workflow execution failed: {e}", exc_info=True)
            raise WorkflowError(f"Workflow failed: {e}") from e
    
    def _stage1_discovery(
        self,
        repo_path: str,
        doc_folder: Optional[str],
        spec_folder: Optional[str],
        test_folder: Optional[str],
        verbose: bool
    ) -> Dict[str, Any]:
        """
        Stage 1: Discovery & Inventory
        
        Uses tree-sitter to scan repository and extract API endpoints.
        Cross-references with existing documentation, specs, and tests.
        
        Args:
            repo_path: Repository path
            doc_folder: Existing documentation folder
            spec_folder: Existing specification folder
            test_folder: Existing test folder
            verbose: Verbose mode
            
        Returns:
            Discovery results with API inventory
        """
        print("Scanning repository for API endpoints...")
        
        # Discover APIs using tree-sitter
        apis = self.api_parser.discover_apis(repo_path)
        
        if verbose:
            print(f"  Found {len(apis)} API endpoints")
        
        # Categorize by type and language
        by_type = {}
        by_language = {}
        
        for api in apis:
            # By type
            api_type = api.api_type
            by_type[api_type] = by_type.get(api_type, 0) + 1
            
            # By language
            language = api.language
            by_language[language] = by_language.get(language, 0) + 1
        
        # Cross-reference with existing artifacts
        if doc_folder:
            print("Cross-referencing with existing documentation...")
            self._cross_reference_docs(apis, doc_folder)
        
        if spec_folder:
            print("Cross-referencing with existing specifications...")
            self._cross_reference_specs(apis, spec_folder)
        
        if test_folder:
            print("Cross-referencing with existing tests...")
            self._cross_reference_tests(apis, test_folder)
        
        # Create inventory table
        if verbose:
            self._display_inventory(apis)
        
        return {
            'apis': apis,
            'by_type': by_type,
            'by_language': by_language
        }
    
    def _stage2_analysis_generation(
        self,
        apis: List[APIEndpoint],
        verbose: bool
    ) -> Dict[str, Any]:
        """
        Stage 2: Analysis & Generation
        
        Parallel processing of endpoints:
        - Analyze code with Bedrock Claude
        - Generate documentation
        - Generate tests (Postman/SoapUI/GraphQL)
        - Generate specifications (OpenAPI/WSDL/GraphQL SDL)
        - Generate test data (CSV)
        
        Args:
            apis: List of discovered API endpoints
            verbose: Verbose mode
            
        Returns:
            Generation results
        """
        # Process all discovered APIs
        apis_to_process = apis
        print(f"Processing {len(apis_to_process)} endpoints with Bedrock agents...")
        
        documented = 0
        tests_generated = 0
        specs_generated = 0
        test_data_files = 0
        
        # Process each API endpoint with Bedrock
        for i, api in enumerate(apis_to_process, 1):
            if verbose:
                print(f"  [{i}/{len(apis_to_process)}] Analyzing {api.endpoint} ({api.api_type})...")
            else:
                print(f"  [{i}/{len(apis_to_process)}] Processing {api.endpoint}...")
            
            try:
                # Read source code for the endpoint
                source_code = self._read_source_code(api)
                
                # Call Bedrock agent for analysis
                analysis = self._call_analysis_agent(api, source_code, verbose)
                
                # Generate documentation based on analysis (if requested)
                documentation = None
                if self.generate_options.get('docs', True):
                    documentation = self._call_documentation_agent(api, analysis, verbose)
                    api.documentation_generated = bool(documentation)
                    documented += 1 if api.documentation_generated else 0
                
                # Generate tests based on analysis (if requested)
                tests = None
                if self.generate_options.get('tests', True):
                    tests = self._call_test_generation_agent(api, analysis, verbose)
                    api.tests_generated = bool(tests)
                    tests_generated += 1 if api.tests_generated else 0
                
                # Generate specification based on analysis (if requested)
                spec = None
                if self.generate_options.get('specs', True):
                    spec = self._call_specification_agent(api, analysis, verbose)
                    api.spec_generated = bool(spec)
                    specs_generated += 1 if api.spec_generated else 0
                
                # Generate test data (if requested)
                test_data = None
                if self.generate_options.get('data', True):
                    test_data = self._call_test_data_agent(api, analysis, verbose)
                    api.test_data_generated = bool(test_data)
                    test_data_files += 1 if api.test_data_generated else 0
                
                # Store generated content on API object
                api.generated_documentation = documentation
                api.generated_tests = tests
                api.generated_spec = spec
                api.generated_test_data = test_data
                
                current_stats = self.token_tracker.get_summary()
                print(f"    ✓ Complete (tokens: {current_stats['total_tokens']:,})")
                
            except Exception as e:
                logger.warning(f"Failed to process {api.endpoint}: {e}")
                if verbose:
                    print(f"    ⚠ Error: {e}")
        
        # Get final token stats
        final_stats = self.token_tracker.get_summary()
        self.token_usage['input'] = final_stats['total_input_tokens']
        self.token_usage['output'] = final_stats['total_output_tokens']
        
        print(f"\n💰 Total tokens used: {final_stats['total_tokens']:,} (${final_stats['estimated_cost']:.4f})")
        
        return {
            'documented': documented,
            'tests_generated': tests_generated,
            'specs_generated': specs_generated,
            'test_data_files': test_data_files
        }
    
    def _stage3_save_report(
        self,
        apis_to_save: List[APIEndpoint],
        discovery_result: Dict[str, Any],
        generation_result: Dict[str, Any],
        output_folder: str,
        verbose: bool
    ) -> Dict[str, Any]:
        """
        Stage 3: Save & Report
        
        Saves all generated artifacts with timestamps and creates final report.
        
        Args:
            apis_to_save: Only the APIs that were actually processed (respects --limit)
            discovery_result: Results from Stage 1 (for reporting total discovered)
            generation_result: Results from Stage 2
            output_folder: Output folder path
            verbose: Verbose mode
            
        Returns:
            Save results with file paths
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_files = []
        
        # All outputs are timestamped - no merging across runs
        # Merging will be implemented later with proper section-level operations
        
        # Get API types present IN THE PROCESSED APIs (not all discovered)
        api_types = set(api.api_type for api in apis_to_save)
        
        # Save timestamped documentation (if generated)
        if self.generate_options.get('docs', True):
            doc_file = os.path.join(output_folder, f"documentation_{timestamp}.md")
            self._save_documentation(apis_to_save, doc_file)
            output_files.append(doc_file)
            print(f"  Saved documentation: {doc_file}")
        
        # Save timestamped REST tests (if generated)
        if self.generate_options.get('tests', True) and 'REST' in api_types:
            rest_tests_file = os.path.join(output_folder, f"tests_rest_{timestamp}.json")
            self._save_rest_tests(apis_to_save, rest_tests_file)
            output_files.append(rest_tests_file)
            print(f"  Saved REST tests: {rest_tests_file}")
        
        # Save timestamped SOAP tests (if generated)
        if self.generate_options.get('tests', True) and 'SOAP' in api_types:
            soap_tests_file = os.path.join(output_folder, f"tests_soap_{timestamp}.xml")
            self._save_soap_tests(apis_to_save, soap_tests_file)
            output_files.append(soap_tests_file)
            print(f"  Saved SOAP tests: {soap_tests_file}")
        
        # Save timestamped REST specifications (if generated)
        if self.generate_options.get('specs', True) and 'REST' in api_types:
            rest_spec_file = os.path.join(output_folder, f"specification_rest_{timestamp}.json")
            self._save_rest_specification(apis_to_save, rest_spec_file)
            output_files.append(rest_spec_file)
            print(f"  Saved REST specification: {rest_spec_file}")
        
        # Save timestamped SOAP specifications (if generated)
        if self.generate_options.get('specs', True) and 'SOAP' in api_types:
            soap_spec_file = os.path.join(output_folder, f"specification_soap_{timestamp}.wsdl")
            self._save_soap_specification(apis_to_save, soap_spec_file)
            output_files.append(soap_spec_file)
            print(f"  Saved SOAP specification: {soap_spec_file}")
        
        # Save timestamped GraphQL specifications (if generated)
        if self.generate_options.get('specs', True) and 'GraphQL' in api_types:
            graphql_spec_file = os.path.join(output_folder, f"specification_graphql_{timestamp}.graphql")
            self._save_graphql_specification(apis_to_save, graphql_spec_file)
            output_files.append(graphql_spec_file)
            print(f"  Saved GraphQL specification: {graphql_spec_file}")
        
        # Save test data (if generated)
        if self.generate_options.get('data', True):
            test_data_file = os.path.join(output_folder, f"test_data_{timestamp}.csv")
            self._save_test_data(apis_to_save, test_data_file)
            output_files.append(test_data_file)
            print(f"  Saved test data: {test_data_file}")
        
        # Save summary report
        report_file = os.path.join(output_folder, f"generation_report_{timestamp}.json")
        self._save_report(discovery_result, generation_result, report_file)
        output_files.append(report_file)
        print(f"  Saved report: {report_file}")
        
        return {
            'output_files': output_files
        }
    
    def _cross_reference_docs(self, apis: List[APIEndpoint], doc_folder: str) -> None:
        """Cross-reference APIs with existing documentation"""
        for api in apis:
            # Simple heuristic: check if endpoint name appears in any .md file
            api.has_documentation = False
            # TODO: Implement actual doc cross-reference logic
    
    def _cross_reference_specs(self, apis: List[APIEndpoint], spec_folder: str) -> None:
        """Cross-reference APIs with existing specifications"""
        for api in apis:
            api.has_specification = False
            # TODO: Implement actual spec cross-reference logic
    
    def _cross_reference_tests(self, apis: List[APIEndpoint], test_folder: str) -> None:
        """Cross-reference APIs with existing tests"""
        for api in apis:
            api.has_tests = False
            # TODO: Implement actual test cross-reference logic
    
    def _display_inventory(self, apis: List[APIEndpoint]) -> None:
        """Display API inventory table"""
        print("\nAPI Inventory:")
        print(f"{'Endpoint':<40} {'Type':<10} {'Lang':<8} {'Docs':<6} {'Tests':<6} {'Spec':<6}")
        print("-" * 80)
        
        for api in apis[:10]:  # Show first 10
            docs = "✓" if api.has_documentation else "✗"
            tests = "✓" if api.has_tests else "✗"
            spec = "✓" if api.has_specification else "✗"
            
            endpoint = api.endpoint[:38] if len(api.endpoint) > 38 else api.endpoint
            print(f"{endpoint:<40} {api.api_type:<10} {api.language:<8} {docs:<6} {tests:<6} {spec:<6}")
        
        if len(apis) > 10:
            print(f"... and {len(apis) - 10} more endpoints")
        print()
    
    def _get_source_files_for_endpoint(self, api: APIEndpoint) -> List[Dict[str, Any]]:
        """Get list of source files related to this endpoint
        
        Args:
            api: APIEndpoint object
            
        Returns:
            List of dictionaries with file path and line information
        """
        source_files = []
        
        # Main implementation file
        if api.file_path and self.repo_path:
            try:
                # Calculate relative path from repo root
                rel_path = os.path.relpath(api.file_path, self.repo_path)
                
                # Estimate line range based on language and endpoint type
                line_start = api.line_number if api.line_number > 0 else 1
                
                # Try to determine end line by reading the file
                line_end = line_start + 50  # Default estimate
                try:
                    with open(api.file_path, 'r', encoding='utf-8', errors='replace') as f:
                        lines = f.readlines()
                        # Simple heuristic: look for next function/method definition or end of block
                        if line_start <= len(lines):
                            indent_level = None
                            for i in range(line_start - 1, min(len(lines), line_start + 200)):
                                line = lines[i]
                                # Track indentation to find end of function/method
                                if indent_level is None and line.strip():
                                    indent_level = len(line) - len(line.lstrip())
                                elif indent_level is not None and line.strip():
                                    current_indent = len(line) - len(line.lstrip())
                                    # Found next top-level definition
                                    if current_indent <= indent_level and i > line_start:
                                        # Check if it's a new function/method
                                        if any(keyword in line for keyword in ['def ', 'func ', 'public ', 'private ', 'protected ', '@']):
                                            line_end = i
                                            break
                except Exception:
                    pass  # Use default estimate
                
                source_files.append({
                    'path': rel_path.replace('\\', '/'),  # Normalize to forward slashes
                    'line_start': line_start,
                    'line_end': line_end,
                    'type': 'implementation'
                })
            except Exception as e:
                logger.debug(f"Could not calculate relative path for {api.file_path}: {e}")
        
        # TODO: Future enhancement - parse imports and find related files
        # This would require reading the source file and analyzing imports/dependencies
        
        return source_files
    
    def _save_documentation(self, apis: List[APIEndpoint], output_file: str) -> None:
        """Save generated documentation to ONE cumulative Markdown file with TOC"""
        
        # Load existing documentation if file exists
        existing_endpoints = set()
        existing_content = []
        if os.path.exists(output_file):
            try:
                with open(output_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    # Extract existing endpoint sections (look for ## headers that are endpoints)
                    for i, line in enumerate(lines):
                        if line.startswith('## ') and not line.startswith('## Table of Contents'):
                            endpoint_name = line[3:].strip()
                            existing_endpoints.add(endpoint_name)
                    # Keep content after TOC for merging
                    toc_end = 0
                    for i, line in enumerate(lines):
                        if line.startswith('---') and i > 5:  # Find separator after TOC
                            toc_end = i + 2
                            break
                    if toc_end > 0:
                        existing_content = lines[toc_end:]
                print(f"  [MERGE] Loaded existing documentation with {len(existing_endpoints)} endpoints")
            except Exception as e:
                print(f"  [WARN] Could not load existing documentation: {e}, creating new")
        
        # Start building the complete documentation
        doc_lines = []
        
        # Header
        doc_lines.append("# API Documentation\n\n")
        doc_lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        doc_lines.append(f"**Total Endpoints:** {len(apis) + len(existing_endpoints)}\n\n")
        
        # Build Table of Contents
        doc_lines.append("## Table of Contents\n\n")
        
        # Collect all endpoints (existing + new)
        all_endpoints = []
        
        # Add existing endpoints to TOC
        for endpoint in sorted(existing_endpoints):
            all_endpoints.append(endpoint)
        
        # Add new endpoints to TOC (skip duplicates)
        new_count = 0
        for api in apis:
            if api.endpoint not in existing_endpoints:
                all_endpoints.append(api.endpoint)
                new_count += 1
        
        # Write TOC
        for endpoint in all_endpoints:
            # Create anchor link
            anchor = endpoint.lower().replace('/', '').replace(' ', '-').replace('_', '-')
            doc_lines.append(f"- [{endpoint}](#{anchor})\n")
        
        doc_lines.append("\n---\n\n")
        
        # Add existing content
        doc_lines.extend(existing_content)
        
        # Add new endpoints
        for api in apis:
            if api.endpoint not in existing_endpoints:
                doc_lines.append(f"## {api.endpoint}\n\n")
                doc_lines.append(f"**Type:** {api.api_type}\n\n")
                doc_lines.append(f"**Method/Operation:** {api.method}\n\n")
                doc_lines.append(f"**Language:** {api.language}\n\n")
                
                # Add source files section
                source_files = self._get_source_files_for_endpoint(api)
                if source_files:
                    doc_lines.append("**Source Files:**\n\n")
                    for src_file in source_files:
                        line_info = f"(lines {src_file['line_start']}-{src_file['line_end']})" if 'line_start' in src_file else ""
                        doc_lines.append(f"- `{src_file['path']}` {line_info}\n")
                    doc_lines.append("\n")
                
                # Write the generated documentation from Bedrock agent
                if hasattr(api, 'generated_documentation') and api.generated_documentation:
                    doc_lines.append(f"{api.generated_documentation}\n\n")
                elif api.description:
                    doc_lines.append(f"**Description:** {api.description}\n\n")
                
                if api.parameters:
                    doc_lines.append("**Parameters:**\n\n")
                    for param in api.parameters:
                        doc_lines.append(f"- `{param}`\n")
                    doc_lines.append("\n")
                
                doc_lines.append("---\n\n")
        
        # Write complete documentation
        with open(output_file, 'w', encoding='utf-8', errors='replace') as f:
            f.writelines(doc_lines)
        
        print(f"  [MERGE] Documentation now contains {len(all_endpoints)} endpoints ({new_count} new, {len(existing_endpoints)} existing)")
    
    def _save_rest_tests(self, apis: List[APIEndpoint], output_file: str) -> None:
        """Save Postman collection for REST APIs (merges with existing collection)"""
        rest_apis = [api for api in apis if api.api_type == 'REST']
        
        # Load existing Postman collection if file exists
        if os.path.exists(output_file):
            try:
                with open(output_file, 'r', encoding='utf-8') as f:
                    postman_collection = json.load(f)
                    print(f"  [MERGE] Loaded existing Postman collection with {len(postman_collection.get('item', []))} requests")
            except Exception as e:
                print(f"  [WARN] Could not load existing collection: {e}, creating new")
                postman_collection = None
        else:
            postman_collection = None
        
        # Initialize new collection if none exists
        if not postman_collection:
            postman_collection = {
                "info": {
                    "name": "Generated API Tests",
                    "description": "Comprehensive test suite generated from source code analysis",
                    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
                },
                "item": [],
                "variable": [
                    {
                        "key": "baseUrl",
                        "value": "https://api.example.com",
                        "type": "string"
                    },
                    {
                        "key": "token",
                        "value": "your-auth-token-here",
                        "type": "string"
                    }
                ]
            }
        
        # Track existing endpoint names to avoid duplicates
        # Organize by endpoint using folders
        endpoint_folders = {}  # endpoint -> folder object
        
        for api in rest_apis:
            endpoint_path = api.endpoint
            
            # Create or get folder for this endpoint
            if endpoint_path not in endpoint_folders:
                folder = {
                    "name": f"{api.method} {endpoint_path}",
                    "item": [],
                    "description": f"Test cases for {api.method} {endpoint_path}"
                }
                endpoint_folders[endpoint_path] = folder
            else:
                folder = endpoint_folders[endpoint_path]
            
            # Use AI-generated tests if available
            if hasattr(api, 'generated_tests') and api.generated_tests:
                test_cases = api.generated_tests.get('test_cases', [])
                if test_cases:
                    # Add all generated test cases to the folder
                    for test_case in test_cases:
                        folder["item"].append(test_case)
                    continue
            
            # Fallback to basic template if no AI-generated tests
            folder["item"].append({
                "name": f"Test {api.method} {api.endpoint}",
                "request": {
                    "method": api.method,
                    "header": [
                        {"key": "Content-Type", "value": "application/json"}
                    ],
                    "url": {
                        "raw": f"{{{{baseUrl}}}}{api.endpoint}",
                        "host": ["{{baseUrl}}"],
                        "path": api.endpoint.split('/')[1:]
                    }
                },
                "event": [
                    {
                        "listen": "test",
                        "script": {
                            "exec": [
                                "pm.test('Status code is 2xx', function() {",
                                "    pm.response.to.be.success;",
                                "});"
                            ]
                        }
                    }
                ]
            })
        
        # Add all folders to collection
        new_count = 0
        for folder in endpoint_folders.values():
            postman_collection["item"].append(folder)
            new_count += len(folder["item"])
        
        print(f"  [ORGANIZE] {len(endpoint_folders)} endpoints, {new_count} test cases")
        
        with open(output_file, 'w', encoding='utf-8', errors='replace') as f:
            json.dump(postman_collection, f, indent=2)
    
    def _save_soap_tests(self, apis: List[APIEndpoint], output_file: str) -> None:
        """Save SoapUI project for SOAP APIs (merges with existing project)"""
        soap_apis = [api for api in apis if api.api_type == 'SOAP']
        
        # Load existing SoapUI project if file exists
        existing_interfaces = []
        if os.path.exists(output_file):
            try:
                with open(output_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Extract existing interfaces (simple text extraction)
                    # This preserves the existing test interfaces
                    import re
                    interface_pattern = r'<con:interface.*?</con:interface>'
                    existing_interfaces = re.findall(interface_pattern, content, re.DOTALL)
                    print(f"  [MERGE] Loaded existing SoapUI project with {len(existing_interfaces)} interfaces")
            except Exception as e:
                print(f"  [WARN] Could not load existing SoapUI project: {e}, creating new")
        
        # SoapUI project XML structure
        soapui_project = '''<?xml version="1.0" encoding="UTF-8"?>
<con:soapui-project name="Generated SOAP Tests" xmlns:con="http://eviware.com/soapui/config">
'''
        
        # Add existing interfaces first
        for interface_xml in existing_interfaces:
            soapui_project += '  ' + interface_xml + '\n'
        
        # Add new interfaces
        new_count = 0
        for api in soap_apis:
            # Use AI-generated tests if available
            if hasattr(api, 'generated_tests') and api.generated_tests:
                test_content = api.generated_tests.get('soapui_content', '')
                if test_content:
                    soapui_project += test_content
                    new_count += 1
                    continue
            
            # Fallback to basic template
            soapui_project += f'''  <con:interface name="{api.endpoint}" type="wsdl">
    <con:operation name="{api.endpoint}">
      <con:request name="Request 1">
        <con:request>
          <!-- Add SOAP envelope here -->
        </con:request>
      </con:operation>
    </con:operation>
  </con:interface>
'''
            new_count += 1
        
        soapui_project += '</con:soapui-project>\n'
        
        print(f"  [MERGE] Added {new_count} new interfaces, total: {len(existing_interfaces) + new_count}")
        
        with open(output_file, 'w', encoding='utf-8', errors='replace') as f:
            f.write(soapui_project)
    
    def _save_graphql_tests(self, apis: List[APIEndpoint], output_file: str) -> None:
        """Save GraphQL query/mutation tests (merges with existing tests)"""
        graphql_apis = [api for api in apis if api.api_type == 'GraphQL']
        
        # Load existing GraphQL tests if file exists
        if os.path.exists(output_file):
            try:
                with open(output_file, 'r', encoding='utf-8') as f:
                    graphql_tests = json.load(f)
                    print(f"  [MERGE] Loaded existing GraphQL tests with {len(graphql_tests.get('tests', []))} tests")
            except Exception as e:
                print(f"  [WARN] Could not load existing tests: {e}, creating new")
                graphql_tests = None
        else:
            graphql_tests = None
        
        # Initialize new tests if none exist
        if not graphql_tests:
            graphql_tests = {
                "info": {
                    "name": "Generated GraphQL Tests",
                    "description": "GraphQL queries and mutations generated from source code analysis"
                },
                "tests": []
            }
        
        # Track existing test names to avoid duplicates
        existing_names = {test['name'] for test in graphql_tests.get('tests', [])}
        new_count = 0
        
        for api in graphql_apis:
            # Use AI-generated tests if available
            if hasattr(api, 'generated_tests') and api.generated_tests:
                test_cases = api.generated_tests.get('test_cases', [])
                if test_cases:
                    for test_case in test_cases:
                        test_name = test_case.get('name', f"{api.method}: {api.endpoint}")
                        if test_name not in existing_names:
                            graphql_tests["tests"].append(test_case)
                            existing_names.add(test_name)
                            new_count += 1
                    continue
            
            # Fallback to basic template
            operation_type = 'query' if api.method == 'Query' else 'mutation'
            test_name = f"{api.method}: {api.endpoint}"
            if test_name not in existing_names:
                graphql_tests["tests"].append({
                    "name": test_name,
                    "operation": operation_type,
                    "query": f"{operation_type} {{\n  {api.endpoint}\n}}",
                    "variables": {}
                })
                existing_names.add(test_name)
                new_count += 1
        
        print(f"  [MERGE] Added {new_count} new tests, total: {len(graphql_tests['tests'])}")
        
        with open(output_file, 'w', encoding='utf-8', errors='replace') as f:
            json.dump(graphql_tests, f, indent=2)
    
    def _save_rest_specification(self, apis: List[APIEndpoint], output_file: str) -> None:
        """Save OpenAPI specification for REST APIs (merges with existing file)"""
        rest_apis = [api for api in apis if api.api_type == 'REST']
        
        # Load existing OpenAPI spec if file exists
        if os.path.exists(output_file):
            try:
                with open(output_file, 'r', encoding='utf-8') as f:
                    openapi_spec = json.load(f)
                    print(f"  [MERGE] Loaded existing OpenAPI spec with {len(openapi_spec.get('paths', {}))} paths")
            except Exception as e:
                print(f"  [WARN] Could not load existing spec: {e}, creating new")
                openapi_spec = None
        else:
            openapi_spec = None
        
        # Initialize new spec if none exists
        if not openapi_spec:
            openapi_spec = {
                "openapi": "3.0.0",
                "info": {
                    "title": "Generated API Specification",
                    "version": "1.0.0",
                    "description": "Comprehensive API specification generated from source code analysis"
                },
                "servers": [
                    {"url": "https://api.example.com", "description": "Production server"},
                    {"url": "https://staging-api.example.com", "description": "Staging server"}
                ],
                "paths": {}
            }
        
        # Merge new endpoints into existing paths
        for api in rest_apis:
            # Use AI-generated specification if available
            if hasattr(api, 'generated_spec') and api.generated_spec:
                # Merge the generated spec into paths
                if isinstance(api.generated_spec, dict):
                    for path, methods in api.generated_spec.items():
                        openapi_spec["paths"][path] = methods
            else:
                # Fallback to basic template if no AI-generated spec
                if api.endpoint not in openapi_spec["paths"]:
                    openapi_spec["paths"][api.endpoint] = {}
                
                method = api.method.lower()
                openapi_spec["paths"][api.endpoint][method] = {
                    "summary": api.description or f"{api.method} {api.endpoint}",
                    "responses": {
                        "200": {
                            "description": "Successful response"
                        }
                    }
                }
        
        print(f"  [MERGE] Total paths after merge: {len(openapi_spec['paths'])}")
        
        with open(output_file, 'w', encoding='utf-8', errors='replace') as f:
            json.dump(openapi_spec, f, indent=2)
    
    def _save_soap_specification(self, apis: List[APIEndpoint], output_file: str) -> None:
        """Save ONE valid WSDL specification for SOAP APIs (merges operations across runs)"""
        import xml.etree.ElementTree as ET
        
        soap_apis = [api for api in apis if api.api_type == 'SOAP']
        
        # Load existing WSDL and parse it
        existing_operations = []
        existing_tree = None
        if os.path.exists(output_file):
            try:
                existing_tree = ET.parse(output_file)
                root = existing_tree.getroot()
                # Extract existing operations from portType
                ns = {'wsdl': 'http://schemas.xmlsoap.org/wsdl/'}
                for op in root.findall('.//wsdl:portType/wsdl:operation', ns):
                    op_name = op.get('name')
                    if op_name:
                        existing_operations.append(op_name)
                print(f"  [MERGE] Loaded existing WSDL with {len(existing_operations)} operations")
            except Exception as e:
                print(f"  [WARN] Could not parse existing WSDL: {e}, creating new")
        
        # Build ONE valid WSDL with all operations
        wsdl = '''<?xml version="1.0" encoding="UTF-8"?>
<definitions xmlns="http://schemas.xmlsoap.org/wsdl/"
             xmlns:soap="http://schemas.xmlsoap.org/wsdl/soap/"
             xmlns:xsd="http://www.w3.org/2001/XMLSchema"
             xmlns:tns="http://example.com/service"
             targetNamespace="http://example.com/service"
             name="GeneratedSOAPService">
  
  <types>
    <xsd:schema targetNamespace="http://example.com/service">
      <!-- Schema definitions for all operations -->
'''
        
        # Collect all operations (existing + new)
        all_operations = {}
        
        # Add existing operations first
        for op_name in existing_operations:
            all_operations[op_name] = {'existing': True}
        
        # Add new operations from current batch
        new_count = 0
        for api in soap_apis:
            if api.endpoint not in all_operations:
                all_operations[api.endpoint] = {
                    'existing': False,
                    'api': api
                }
                new_count += 1
        
        # Add XSD types for each operation
        for op_name, op_info in all_operations.items():
            wsdl += f'''      <!-- Types for {op_name} -->
      <xsd:element name="{op_name}Request">
        <xsd:complexType>
          <xsd:sequence>
            <!-- Add parameters here -->
          </xsd:sequence>
        </xsd:complexType>
      </xsd:element>
      <xsd:element name="{op_name}Response">
        <xsd:complexType>
          <xsd:sequence>
            <!-- Add return values here -->
          </xsd:sequence>
        </xsd:complexType>
      </xsd:element>
'''
        
        wsdl += '''    </xsd:schema>
  </types>
  
'''
        
        # Messages for all operations
        for op_name in all_operations.keys():
            wsdl += f'''  <message name="{op_name}Request">
    <part name="parameters" element="tns:{op_name}Request"/>
  </message>
  
  <message name="{op_name}Response">
    <part name="parameters" element="tns:{op_name}Response"/>
  </message>
  
'''
        
        # Port type with all operations
        wsdl += '''  <portType name="ServicePortType">
'''
        for op_name in all_operations.keys():
            wsdl += f'''    <operation name="{op_name}">
      <input message="tns:{op_name}Request"/>
      <output message="tns:{op_name}Response"/>
    </operation>
'''
        
        wsdl += '''  </portType>
  
  <binding name="ServiceBinding" type="tns:ServicePortType">
    <soap:binding style="document" transport="http://schemas.xmlsoap.org/soap/http"/>
'''
        
        for op_name in all_operations.keys():
            wsdl += f'''    <operation name="{op_name}">
      <soap:operation soapAction="urn:{op_name}"/>
      <input>
        <soap:body use="literal"/>
      </input>
      <output>
        <soap:body use="literal"/>
      </output>
    </operation>
'''
        
        wsdl += '''  </binding>
  
  <service name="GeneratedSOAPService">
    <documentation>SOAP service generated from source code analysis</documentation>
    <port name="ServicePort" binding="tns:ServiceBinding">
      <soap:address location="http://example.com/service"/>
    </port>
  </service>
  
</definitions>
'''
        
        with open(output_file, 'w', encoding='utf-8', errors='replace') as f:
            f.write(wsdl)
        
        print(f"  [MERGE] WSDL now contains {len(all_operations)} operations ({new_count} new, {len(existing_operations)} existing)")
    
    def _save_graphql_specification(self, apis: List[APIEndpoint], output_file: str) -> None:
        """Save GraphQL SDL schema (merges with existing schema)"""
        graphql_apis = [api for api in apis if api.api_type == 'GraphQL']
        
        # Load existing GraphQL schema if file exists
        existing_schema = ''
        if os.path.exists(output_file):
            try:
                with open(output_file, 'r', encoding='utf-8') as f:
                    existing_schema = f.read()
                    print(f"  [MERGE] Loaded existing GraphQL schema")
            except Exception as e:
                print(f"  [WARN] Could not load existing schema: {e}, creating new")
        
        # Group by Query/Mutation
        queries = [api for api in graphql_apis if api.method == 'Query']
        mutations = [api for api in graphql_apis if api.method == 'Mutation']
        
        schema = existing_schema
        if existing_schema and not existing_schema.endswith('\n'):
            schema += '\n'
        
        if queries:
            schema += '# New Queries\n'
            schema += 'type Query {\n'
            for api in queries:
                # Use AI-generated spec if available
                if hasattr(api, 'generated_spec') and api.generated_spec:
                    schema += api.generated_spec.get('field_definition', f'  {api.endpoint}: String\n')
                else:
                    schema += f'  {api.endpoint}: String\n'
            schema += '}\n\n'
        
        if mutations:
            schema += '# New Mutations\n'
            schema += 'type Mutation {\n'
            for api in mutations:
                # Use AI-generated spec if available
                if hasattr(api, 'generated_spec') and api.generated_spec:
                    schema += api.generated_spec.get('field_definition', f'  {api.endpoint}: String\n')
                else:
                    schema += f'  {api.endpoint}: String\n'
            schema += '}\n'
        
        with open(output_file, 'w', encoding='utf-8', errors='replace') as f:
            f.write(schema)
    
    def _save_test_data(self, apis: List[APIEndpoint], output_file: str) -> None:
        """Save test data as CSV for table-driven testing"""
        import csv
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Enhanced CSV header for table-driven testing
            writer.writerow([
                'test_scenario',
                'endpoint', 
                'method',
                'headers',
                'request_body',
                'expected_status',
                'expected_fields',
                'expected_values',
                'assertion_type'
            ])
            
            for api in apis:
                # Use LLM-generated test data if available
                if hasattr(api, 'generated_test_data') and api.generated_test_data:
                    test_data_obj = api.generated_test_data
                    if isinstance(test_data_obj, dict) and 'test_data' in test_data_obj:
                        for test_case in test_data_obj['test_data']:
                            writer.writerow([
                                test_case.get('test_scenario', 'unknown'),
                                test_case.get('endpoint', api.endpoint),
                                test_case.get('method', api.method),
                                test_case.get('headers', '{}'),
                                test_case.get('request_body', test_case.get('request_payload', '{}')),
                                test_case.get('expected_status', 200),
                                test_case.get('expected_fields', ''),
                                test_case.get('expected_values', ''),
                                test_case.get('assertion_type', test_case.get('test_type', 'functional'))
                            ])
                        continue
                
                # Fallback: Generate basic examples if no LLM data
                # Happy path
                writer.writerow([
                    'happy_path',
                    api.endpoint,
                    api.method,
                    '{"Content-Type": "application/json"}',
                    '{}',
                    200,
                    'status',
                    'status=success',
                    'functional'
                ])
                
                # Error case
                writer.writerow([
                    'invalid_request',
                    api.endpoint,
                    api.method,
                    '{"Content-Type": "application/json"}',
                    '{"invalid": true}',
                    400,
                    'error,message',
                    'error=true',
                    'validation'
                ])
    
    def _save_report(
        self,
        discovery_result: Dict[str, Any],
        generation_result: Dict[str, Any],
        output_file: str
    ) -> None:
        """Save final generation report"""
        # Get accurate token usage from tracker
        token_summary = self.token_tracker.get_summary()
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "discovery": {
                "total_apis": len(discovery_result['apis']),
                "by_type": discovery_result['by_type'],
                "by_language": discovery_result['by_language']
            },
            "generation": generation_result,
            "token_usage": {
                "total_calls": token_summary['total_calls'],
                "input_tokens": token_summary['total_input_tokens'],
                "output_tokens": token_summary['total_output_tokens'],
                "total_tokens": token_summary['total_tokens'],
                "by_agent": token_summary['agent_breakdown']
            },
            "cost_estimate": {
                "total_usd": round(token_summary['estimated_cost'], 4),
                "input_cost_usd": round(sum(
                    stats['input_tokens'] / 1_000_000 * self._get_model_pricing(model_id)['input']
                    for model_id, stats in token_summary['model_breakdown'].items()
                ), 4) if token_summary['model_breakdown'] else 0.0,
                "output_cost_usd": round(sum(
                    stats['output_tokens'] / 1_000_000 * self._get_model_pricing(model_id)['output']
                    for model_id, stats in token_summary['model_breakdown'].items()
                ), 4) if token_summary['model_breakdown'] else 0.0,
                "by_model": {
                    model_id: {
                        "calls": stats['calls'],
                        "input_tokens": stats['input_tokens'],
                        "output_tokens": stats['output_tokens'],
                        "cost_usd": round(stats['cost'], 4),
                        "pricing_per_1m_tokens": self._get_model_pricing(model_id)
                    }
                    for model_id, stats in token_summary['model_breakdown'].items()
                } if token_summary['model_breakdown'] else {}
            },
            "execution_time_seconds": round(time.time() - self.start_time if self.start_time else 0, 2)
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
    
    def _get_model_pricing(self, model_id: str) -> Dict[str, float]:
        """Get pricing for a model from token tracker's pricing table"""
        from utils.token_tracker import MODEL_PRICING
        return MODEL_PRICING.get(model_id, MODEL_PRICING['default'])
    
    def _read_source_code(self, api: APIEndpoint) -> str:
        """Read source code for the API endpoint using code-mapper or fallback"""
        # Try code-mapper first (more accurate, uses tree-sitter)
        if CODE_MAPPER_AVAILABLE:
            source = self._read_source_code_with_mapper(api)
            if source:
                return source
        
        # Fallback to manual extraction
        return self._read_source_code_fallback(api)
    
    def _read_source_code_with_mapper(self, api: APIEndpoint) -> Optional[str]:
        """Use code-mapper to extract full function definition and related code"""
        try:
            # Configure code-mapper for single file analysis
            config = MapperConfig(
                verbose=False,
                languages=[api.language] if api.language else None,
                show_signatures_only=False
            )
            
            # Parse the file containing the API
            parser = TreeSitterParser(config)
            file_map = parser.parse_file(Path(api.file_path))
            
            if not file_map or not file_map.map or 'definitions' not in file_map.map:
                return None
            
            # For Go routes.go files, find and parse the handler file
            if api.language == 'go' and 'routes' in api.file_path.lower():
                handler_code = self._get_go_handler_with_mapper(api, file_map)
                if handler_code:
                    return handler_code
            
            # Find the function/method definition at or near the API line
            definitions = file_map.map['definitions']
            target_def = self._find_definition_near_line(definitions, api.line_number)
            
            if target_def:
                # Read the full function/method code
                with open(api.file_path, 'r', encoding='utf-8', errors='replace') as f:
                    lines = f.readlines()
                start_line = max(0, target_def['line'] - 1)
                end_line = min(len(lines), target_def.get('end_line', target_def['line'] + 50))
                
                code = ''.join(lines[start_line:end_line])
                
                # Add related imports and calls if available
                if 'imports' in file_map.map:
                    imports = '\n'.join(file_map.map['imports'][:10])  # Top 10 imports
                    code = f"// Related imports:\n{imports}\n\n{code}"
                
                return code
            
            return None
        except Exception as e:
            logger.debug(f"Code-mapper extraction failed: {e}")
            return None
    
    def _find_definition_near_line(self, definitions: List[Dict], target_line: int, max_distance: int = 100) -> Optional[Dict]:
        """Find the definition closest to target line"""
        best_match = None
        best_distance = max_distance
        
        def search_defs(defs: List[Dict], depth: int = 0):
            nonlocal best_match, best_distance
            for defn in defs:
                line = defn.get('line', 0)
                distance = abs(line - target_line)
                
                # If this definition contains the target line
                end_line = defn.get('end_line', line + 1)
                if line <= target_line <= end_line:
                    best_match = defn
                    best_distance = 0
                    return
                
                # Track closest definition
                if distance < best_distance:
                    best_match = defn
                    best_distance = distance
                
                # Search children
                if 'children' in defn and defn['children']:
                    search_defs(defn['children'], depth + 1)
        
        search_defs(definitions)
        return best_match
    
    def _get_go_handler_with_mapper(self, api: APIEndpoint, routes_map: Any) -> Optional[str]:
        """Use code-mapper to find and parse Go handler implementation"""
        try:
            # Extract handler name from routes file
            import re
            with open(api.file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                if api.line_number > 0 and api.line_number <= len(lines):
                    route_line = lines[api.line_number - 1]
                    handler_match = re.search(r'handlers\.(\w+)', route_line)
                    
                    if handler_match:
                        handler_name = handler_match.group(1)
                        
                        # Find handlers directory
                        routes_dir = os.path.dirname(api.file_path)
                        handlers_dir = os.path.join(routes_dir, '..', 'handlers')
                        
                        if os.path.exists(handlers_dir):
                            # Use code-mapper to find the handler function
                            config = MapperConfig(verbose=False, languages=['go'], show_signatures_only=False)
                            parser = TreeSitterParser(config)
                            
                            # Search handler files
                            for handler_file in os.listdir(handlers_dir):
                                if handler_file.endswith('.go'):
                                    handler_path = Path(os.path.join(handlers_dir, handler_file))
                                    handler_map = parser.parse_file(handler_path)
                                    
                                    if handler_map and handler_map.map and 'definitions' in handler_map.map:
                                        # Find the handler function
                                        def find_handler(defs):
                                            for defn in defs:
                                                if handler_name in defn.get('signature', ''):
                                                    return defn
                                                if 'children' in defn:
                                                    result = find_handler(defn['children'])
                                                    if result:
                                                        return result
                                            return None
                                        
                                        handler_def = find_handler(handler_map.map['definitions'])
                                        if handler_def:
                                            # Read the complete handler function
                                            with open(handler_path, 'r', encoding='utf-8') as hf:
                                                lines = hf.readlines()
                                            start = max(0, handler_def['line'] - 5)  # Include comments
                                            end = min(len(lines), handler_def.get('end_line', handler_def['line'] + 100))
                                            return ''.join(lines[start:end])
            return None
        except Exception as e:
            logger.debug(f"Go handler extraction with mapper failed: {e}")
            return None
    
    def _read_source_code_fallback(self, api: APIEndpoint) -> str:
        """Fallback method when code-mapper is unavailable"""
        try:
            with open(api.file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
                lines = content.split('\n')
            
            # For Go routes.go files, try to find the handler implementation
            if api.language == 'go' and 'routes' in api.file_path.lower():
                handler_code = self._find_go_handler_implementation(api, content, lines)
                if handler_code:
                    return handler_code
            
            # Read larger context (100 lines before/after) to capture full functions
            start_line = max(0, api.line_number - 100)
            end_line = min(len(lines), api.line_number + 100)
            
            source_code = '\n'.join(lines[start_line:end_line])
            return source_code
        except Exception as e:
            logger.warning(f"Failed to read source code for {api.endpoint}: {e}")
            return ""
    
    def _find_go_handler_implementation(self, api: APIEndpoint, routes_content: str, routes_lines: List[str]) -> str:
        """Find the actual Go handler function implementation"""
        try:
            # Get the route registration line
            if api.line_number > 0 and api.line_number <= len(routes_lines):
                route_line = routes_lines[api.line_number - 1]
                
                # Extract handler name (e.g., "handlers.CreateAccountHandler")
                import re
                handler_match = re.search(r'handlers\.(\w+)', route_line)
                if handler_match:
                    handler_name = handler_match.group(1)
                    
                    # Find the handlers directory
                    import os
                    routes_dir = os.path.dirname(api.file_path)
                    handlers_dir = os.path.join(routes_dir, '..', 'handlers')
                    
                    if os.path.exists(handlers_dir):
                        # Search for the handler function in handlers directory
                        for handler_file in os.listdir(handlers_dir):
                            if handler_file.endswith('.go'):
                                handler_path = os.path.join(handlers_dir, handler_file)
                                with open(handler_path, 'r', encoding='utf-8', errors='replace') as hf:
                                    handler_content = hf.read()
                                    
                                # Look for the function definition - use simpler approach
                                # Find function start
                                func_start_pattern = rf'func {handler_name}\s*\([^)]*\)\s*{{'
                                func_start_match = re.search(func_start_pattern, handler_content)
                                if func_start_match:
                                    # Find matching closing brace by counting braces
                                    start_pos = func_start_match.start()
                                    brace_count = 0
                                    in_function = False
                                    func_end = start_pos
                                    
                                    for i in range(func_start_match.end(), len(handler_content)):
                                        char = handler_content[i]
                                        if char == '{':
                                            brace_count += 1
                                            in_function = True
                                        elif char == '}':
                                            if brace_count == 0 and in_function:
                                                func_end = i + 1
                                                break
                                            brace_count -= 1
                                    
                                    if func_end > start_pos:
                                        # Get function with some context before (comments, etc.)
                                        context_start = max(0, handler_content.rfind('\n\n', 0, start_pos))
                                        return handler_content[context_start:func_end]
            return None
        except Exception as e:
            logger.debug(f"Could not find handler implementation: {e}")
            return None
    
    def _safe_extract_xml_or_json(self, content: str, agent_name: str) -> Optional[Dict[str, Any]]:
        """
        Extract structured data from LLM response - handles both JSON and XML.
        For SOAP/XML responses, this allows the LLM to return natural XML format.
        """
        import xml.etree.ElementTree as ET
        
        # First, try JSON extraction
        json_result = self._safe_extract_json(content, agent_name)
        if json_result is not None:
            return json_result
        
        # If JSON fails, check if it's XML
        logger.debug(f"{agent_name}: JSON extraction failed, checking for XML")
        
        # Look for XML content
        xml_indicators = ['<?xml', '<soap:', '<soapenv:', '<wsdl:', '<testcase', '<testsuite', '<test>']
        is_xml = any(indicator in content.lower() for indicator in xml_indicators)
        
        if not is_xml:
            logger.debug(f"{agent_name}: Content doesn't appear to be XML either")
            return None
        
        try:
            # Extract XML from markdown code blocks if present
            xml_content = content
            if '```xml' in content:
                xml_content = content.split('```xml')[1].split('```')[0]
            elif '```' in content:
                xml_content = content.split('```')[1].split('```')[0]
            
            # Try to parse as XML
            xml_content = xml_content.strip()
            root = ET.fromstring(xml_content)
            
            logger.info(f"{agent_name}: Successfully parsed XML response, converting to structured format")
            
            # Convert XML to expected JSON structure based on agent type
            # This is agent-specific conversion logic
            return self._convert_xml_to_dict(root, agent_name)
            
        except ET.ParseError as e:
            logger.warning(f"{agent_name}: XML parsing failed: {e}")
            logger.debug(f"{agent_name}: First 300 chars: {content[:300]}")
            return None
        except Exception as e:
            logger.warning(f"{agent_name}: Unexpected error in XML extraction: {e}")
            return None
    
    def _convert_xml_to_dict(self, root: Any, agent_name: str) -> Optional[Dict[str, Any]]:
        """Convert XML structure to expected dictionary format based on agent type"""
        import xml.etree.ElementTree as ET
        
        # Handle SOAP test data XML (testSuite with testCase elements)
        if agent_name == 'test_data' and (root.tag == 'testSuite' or root.tag == 'testCase'):
            try:
                test_data = []
                
                # If root is testSuite, iterate through testCase children
                test_cases = root.findall('.//testCase') if root.tag == 'testSuite' else [root]
                
                for test_case in test_cases:
                    name = test_case.get('name', 'Test case')
                    test_type = test_case.get('type', 'valid')
                    
                    # Extract description
                    desc_elem = test_case.find('description')
                    description = desc_elem.text if desc_elem is not None and desc_elem.text else name
                    
                    # Extract request SOAP envelope
                    request_elem = test_case.find('request')
                    request_payload = ""
                    if request_elem is not None:
                        # Convert request XML back to string
                        envelope = request_elem.find('.//{http://schemas.xmlsoap.org/soap/envelope/}Envelope')
                        if envelope is None:
                            envelope = request_elem.find('.//Envelope')
                        if envelope is not None:
                            request_payload = ET.tostring(envelope, encoding='unicode')
                    
                    # Extract expected response SOAP envelope
                    response_elem = test_case.find('expectedResponse')
                    expected_response = ""
                    if response_elem is not None:
                        envelope = response_elem.find('.//{http://schemas.xmlsoap.org/soap/envelope/}Envelope')
                        if envelope is None:
                            envelope = response_elem.find('.//Envelope')
                        if envelope is not None:
                            expected_response = ET.tostring(envelope, encoding='unicode')
                    
                    test_data.append({
                        "endpoint": name,
                        "method": "POST",
                        "request_payload": request_payload,
                        "expected_response": expected_response,
                        "test_type": test_type,
                        "description": description
                    })
                
                logger.info(f"{agent_name}: Converted {len(test_data)} test cases from XML to dict")
                return {"test_data": test_data}
                
            except Exception as e:
                logger.warning(f"{agent_name}: Failed to convert SOAP test XML: {e}")
                return None
        
        # For other XML types, return None for now
        logger.info(f"{agent_name}: XML detected (root tag: {root.tag}), but no converter for this type")
        return None
    
    def _safe_extract_json(self, content: str, agent_name: str) -> Optional[Dict[str, Any]]:
        """Safely extract JSON from LLM response with multiple fallback strategies"""
        original_content = content  # Keep for debugging
        
        # Strategy 1: Clean markdown code blocks
        if '```json' in content:
            try:
                content = content.split('```json')[1].split('```')[0]
            except IndexError:
                pass
        elif '```' in content:
            try:
                content = content.split('```')[1].split('```')[0]
            except IndexError:
                pass
        
        # Strategy 2: Try direct parse
        try:
            return json.loads(content.strip())
        except json.JSONDecodeError as e:
            logger.debug(f"{agent_name}: Initial JSON parse failed: {e}")
        
        # Strategy 3: Find JSON object boundaries (look for outermost braces)
        try:
            # Find first { and last }
            start = content.find('{')
            end = content.rfind('}')
            if start != -1 and end != -1 and end > start:
                json_str = content[start:end+1]
                return json.loads(json_str)
        except (json.JSONDecodeError, ValueError) as e:
            logger.debug(f"{agent_name}: Boundary extraction failed: {e}")
        
        # Strategy 4: Try to fix common JSON issues
        try:
            # Remove trailing commas before } or ]
            import re
            fixed = re.sub(r',\s*([}\]])', r'\1', content)
            # Remove control characters that might break JSON
            fixed = ''.join(char for char in fixed if ord(char) >= 32 or char in '\n\r\t')
            return json.loads(fixed.strip())
        except (json.JSONDecodeError, ValueError) as e:
            logger.debug(f"{agent_name}: JSON repair failed: {e}")
        
        # Strategy 5: Try to find JSON in original content (before code block removal)
        try:
            start = original_content.find('{')
            end = original_content.rfind('}')
            if start != -1 and end != -1 and end > start:
                json_str = original_content[start:end+1]
                return json.loads(json_str)
        except (json.JSONDecodeError, ValueError) as e:
            logger.debug(f"{agent_name}: Original content extraction failed: {e}")
        
        # Strategy 6: Last resort - log detailed info and return None
        logger.warning(f"{agent_name}: All JSON extraction strategies failed")
        logger.debug(f"{agent_name}: Content length: {len(original_content)}")
        logger.debug(f"{agent_name}: First 500 chars: {original_content[:500]}")
        if len(original_content) > 500:
            logger.debug(f"{agent_name}: Last 500 chars: {original_content[-500:]}")
        
        # Try to log the specific JSON error from the most promising strategy (boundary extraction)
        try:
            start = content.find('{')
            end = content.rfind('}')
            if start != -1 and end != -1 and end > start:
                json_str = content[start:end+1]
                json.loads(json_str)  # This should fail
        except json.JSONDecodeError as e:
            logger.warning(f"{agent_name}: JSON parse error at position {e.pos}: {e.msg}")
            logger.debug(f"{agent_name}: Error context: ...{json_str[max(0,e.pos-50):min(len(json_str),e.pos+50)]}...")
        
        return None
    
    def _call_analysis_agent(self, api: APIEndpoint, source_code: str, verbose: bool) -> Dict[str, Any]:
        """Call Bedrock to analyze API endpoint code"""
        
        # Use SOAP-specific prompts if available and API is SOAP
        if api.api_type == 'SOAP' and SOAP_PROMPTS_AVAILABLE:
            system_prompt = SOAP_ANALYSIS_SYSTEM_PROMPT
            user_prompt = SOAP_ANALYSIS_USER_PROMPT_TEMPLATE.format(
                endpoint=api.endpoint,
                method=api.method,
                language=api.language,
                source_code=source_code
            )
        # Use GraphQL-specific prompts if available and API is GraphQL
        elif api.api_type == 'GraphQL' and GRAPHQL_PROMPTS_AVAILABLE:
            system_prompt = GRAPHQL_ANALYSIS_SYSTEM_PROMPT
            user_prompt = GRAPHQL_ANALYSIS_USER_PROMPT_TEMPLATE.format(
                endpoint=api.endpoint,
                method=api.method,
                language=api.language,
                source_code=source_code
            )
        else:
            # Generic REST/other prompts
            system_prompt = """You are an expert code analyst specializing in API endpoint analysis.
Your job is to deeply understand what an API endpoint does by analyzing its source code.

Analyze the code and extract:
1. What the endpoint does (business logic)
2. Input parameters (query params, path params, body)
3. Response structure
4. Error handling
5. Edge cases
6. Security considerations"""
            
            user_prompt = f"""Analyze this API endpoint:

**Endpoint:** {api.endpoint}
**Method:** {api.method}
**Language:** {api.language}

**Source Code:**
```
{source_code}
```

Provide a detailed analysis in JSON format:
{{
  "description": "What this endpoint does",
  "parameters": [
    {{"name": "param_name", "type": "string", "required": true, "description": "..."}}
  ],
  "response_schema": {{"field": "type", ...}},
  "business_logic": "Detailed explanation",
  "edge_cases": ["case1", "case2"],
  "security": "Security considerations"
}}

Respond with ONLY the JSON, no other text."""
        
        try:
            response = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=[{"role": "user", "content": [{"text": user_prompt}]}],
                system=[{"text": system_prompt}],
                inferenceConfig={
                    "maxTokens": 4096,  # Increased to prevent truncation for complex endpoints
                    "temperature": 0.3,
                }
            )
            
            # Track tokens
            self.token_tracker.track_request(
                response=response,
                model_id=self.model_id,
                agent_name='analysis'
            )
            
            content = response['output']['message']['content'][0]['text']
            
            # Debug: Print prompt and response
            print(f"\n{'='*80}")
            print(f"ANALYSIS AGENT - {api.api_type} - {api.endpoint}")
            print(f"{'='*80}")
            print(f"\n[SYSTEM PROMPT]:\n{system_prompt}\n")
            print(f"\n[USER PROMPT]:\n{user_prompt[:1000]}...\n")
            print(f"\n[LLM RESPONSE]:\n{content[:2000]}...\n")
            print(f"{'='*80}\n")
            
            # Safely extract JSON
            analysis = self._safe_extract_json(content, 'analysis')
            
            if analysis is None:
                logger.warning(f"Analysis agent returned invalid JSON for {api.endpoint}")
                return {}
            
            if verbose:
                print(f"    ✓ Analysis complete")
            
            return analysis
        except Exception as e:
            logger.warning(f"Analysis agent failed for {api.endpoint}: {e}")
            return {}
    
    def _call_documentation_agent(self, api: APIEndpoint, analysis: Dict[str, Any], verbose: bool) -> str:
        """Generate documentation using Bedrock"""
        system_prompt = """You are a technical writer creating clear, concise API documentation.
Generate comprehensive but readable documentation for developers following a consistent template."""
        
        user_prompt = f"""Generate Markdown documentation for this API endpoint using the EXACT template below:

**Endpoint:** {api.endpoint}
**Method:** {api.method}
**Analysis:**
{json.dumps(analysis, indent=2)}

Use this EXACT structure (include all sections):

# {{METHOD}} {{endpoint}}

## Description
[Comprehensive description of what this endpoint does and its purpose]

## Endpoint Details
- **URL:** `{{endpoint}}`
- **Method:** `{{method}}`
- **Authentication:** [Auth requirements]
- **Content-Type:** `application/json`

## Parameters
[If parameters exist, create a table. If none, state "This endpoint accepts no parameters."]

| Parameter | Type | Required | Location | Description |
|-----------|------|----------|----------|-------------|
| ... | ... | ... | ... | ... |

## Request Example

```http
{{METHOD}} {{endpoint}} HTTP/1.1
Host: api.example.com
```

### cURL Example
```bash
curl -X {{METHOD}} https://api.example.com{{endpoint}}
```

### JavaScript Example
```javascript
// Fetch API example
```

### Python Example
```python
import requests
# Example code
```

## Response

### Success Response
**Status Code:** `200 OK`

**Response Body:**
```json
{{
  // Example response
}}
```

### Response Schema
| Field | Type | Description |
|-------|------|-------------|
| ... | ... | ... |

## Error Codes
| Status Code | Description |
|-------------|-------------|
| 200 | Success |
| 400 | Bad Request |
| 401 | Unauthorized |
| ... | ... |

## Usage Notes

### Intended Use Cases
- [Use case 1]
- [Use case 2]

### Important Considerations
1. [Consideration 1]
2. [Consideration 2]

### Best Practices
- [Practice 1]
- [Practice 2]

## Example Integration
[Provide a real-world integration example if applicable, e.g., Kubernetes config, Docker Compose, etc.]

Respond with ONLY the Markdown text following this exact template. Do not include code fences around the entire response."""
        
        try:
            response = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=[{"role": "user", "content": [{"text": user_prompt}]}],
                system=[{"text": system_prompt}],
                inferenceConfig={
                    "maxTokens": 4096,  # Increased for comprehensive docs with multiple examples
                    "temperature": 0.1,  # Very low for maximum consistency across endpoints
                }
            )
            
            # Track tokens
            self.token_tracker.track_request(
                response=response,
                model_id=self.model_id,
                agent_name='documentation'
            )
            
            documentation = response['output']['message']['content'][0]['text']
            
            # Debug: Print prompt and response
            print(f"\n{'='*80}")
            print(f"DOCUMENTATION AGENT - {api.api_type} - {api.endpoint}")
            print(f"{'='*80}")
            print(f"\n[SYSTEM PROMPT]:\n{system_prompt}\n")
            print(f"\n[USER PROMPT]:\n{user_prompt[:1000]}...\n")
            print(f"\n[LLM RESPONSE]:\n{documentation[:2000]}...\n")
            print(f"{'='*80}\n")
            
            # Sanitize any problematic characters while preserving emojis
            try:
                # Ensure the documentation is valid UTF-8
                documentation = documentation.encode('utf-8', errors='ignore').decode('utf-8')
            except Exception:
                # If encoding fails, strip non-ASCII as fallback
                documentation = documentation.encode('ascii', errors='ignore').decode('ascii')
            
            if verbose:
                print(f"    ✓ Documentation generated")
            
            return documentation
        except Exception as e:
            logger.warning(f"Documentation agent failed for {api.endpoint}: {e}")
            return ""
    
    def _call_test_generation_agent(self, api: APIEndpoint, analysis: Dict[str, Any], verbose: bool) -> Dict[str, Any]:
        """Generate test cases using Bedrock"""
        
        # API-type specific prompts
        if api.api_type == 'SOAP':
            return self._call_soap_test_generation_agent(api, analysis, verbose)
        elif api.api_type == 'GraphQL':
            return self._call_graphql_test_generation_agent(api, analysis, verbose)
        else:  # REST (default)
            return self._call_rest_test_generation_agent(api, analysis, verbose)
    
    def _call_rest_test_generation_agent(self, api: APIEndpoint, analysis: Dict[str, Any], verbose: bool) -> Dict[str, Any]:
        """Generate REST test cases using Bedrock"""
        system_prompt = """You are a QA engineer creating comprehensive, executable API test cases.
Generate realistic test scenarios in Postman collection format with actual data."""
        
        # Build the prompt - avoid complex f-string escaping by using template
        endpoint_path_parts = json.dumps(api.endpoint.split('/')[1:])
        analysis_json = json.dumps(analysis, indent=2)
        
        user_prompt = f"""Generate comprehensive test cases for this API endpoint:

**Endpoint:** {api.endpoint}
**Method:** {api.method}
**Type:** {api.api_type}
**Analysis:**
{analysis_json}

Create test cases in Postman collection item format. Return a JSON object with test_cases array.
Each test case should include:
- name: Descriptive test name
- request: object with method, header array, body object (mode and raw), url object
- event: array with test script containing pm.test assertions

Example structure:
{{
  "test_cases": [
    {{
      "name": "Happy path - valid request",
      "request": {{
        "method": "{api.method}",
        "header": [
          {{"key": "Content-Type", "value": "application/json"}},
          {{"key": "Authorization", "value": "Bearer {{{{token}}}}"}}
        ],
        "body": {{
          "mode": "raw",
          "raw": "{{\\"example\\": \\"data\\"}}"
        }},
        "url": {{
          "raw": "{{{{baseUrl}}}}{api.endpoint}",
          "host": ["{{{{baseUrl}}}}"],
          "path": {endpoint_path_parts}
        }}
      }},
      "event": [
        {{
          "listen": "test",
          "script": {{
            "exec": [
              "pm.test('Status code is 200', () => pm.response.to.have.status(200));",
              "pm.test('Response is valid JSON', () => pm.response.to.be.json);"
            ]
          }}
        }}
      ]
    }}
  ]
}}

Generate 3-5 test cases covering:
1. Happy path (valid request, 200 expected)
2. Missing required fields (400 expected)
3. Invalid data format (400 expected)  
4. Unauthorized access (401 expected if auth needed)
5. Edge case or special scenario

Include realistic request data, appropriate headers, and pm.test assertions.
Respond with ONLY the JSON object, no other text."""
        
        try:
            response = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=[{"role": "user", "content": [{"text": user_prompt}]}],
                system=[{"text": system_prompt}],
                inferenceConfig={
                    "maxTokens": 5120,  # Increased for 5+ detailed test cases with assertions
                    "temperature": 0.2,  # Low for consistent test structure
                }
            )
            
            # Track tokens
            self.token_tracker.track_request(
                response=response,
                model_id=self.model_id,
                agent_name='test_generation'
            )
            
            content = response['output']['message']['content'][0]['text']
            
            # Debug: Print prompt and response
            print(f"\n{'='*80}")
            print(f"TEST GENERATION AGENT - REST - {api.endpoint}")
            print(f"{'='*80}")
            print(f"\n[SYSTEM PROMPT]:\n{system_prompt}\n")
            print(f"\n[USER PROMPT]:\n{user_prompt[:1000]}...\n")
            print(f"\n[LLM RESPONSE]:\n{content[:2000]}...\n")
            print(f"{'='*80}\n")
            
            # Safely extract JSON
            tests = self._safe_extract_json(content, 'test_generation')
            
            if tests is None:
                logger.warning(f"Test generation agent returned invalid JSON for {api.endpoint}")
                return {}
            
            if verbose:
                print(f"    ✓ Tests generated")
            
            return tests
        except Exception as e:
            logger.warning(f"Test generation agent failed for {api.endpoint}: {e}")
            return {}
    
    def _call_soap_test_generation_agent(self, api: APIEndpoint, analysis: Dict[str, Any], verbose: bool) -> Dict[str, Any]:
        """Generate SOAP test cases using Bedrock - returns native SoapUI XML"""
        system_prompt = """You are a QA engineer creating SoapUI test cases for SOAP web services.
Generate complete SoapUI project XML with realistic SOAP envelope requests.
Return native SoapUI XML format."""
        
        user_prompt = f"""Generate SoapUI test cases for this SOAP operation:

**Operation:** {api.endpoint}
**Analysis:**
{json.dumps(analysis, indent=2)}

Create a complete SoapUI test suite with multiple test cases:

<con:soapui-project name="{api.endpoint} Test Suite" xmlns:con="http://eviware.com/soapui/config">
  <con:testSuite name="{api.endpoint} Tests">
    
    <!-- Test Case 1: Valid Request -->
    <con:testCase name="Valid Request">
      <con:request>
        <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/">
          <soapenv:Header/>
          <soapenv:Body>
            <!-- Complete SOAP request with realistic values -->
          </soapenv:Body>
        </soapenv:Envelope>
      </con:request>
      <con:assertion type="Valid HTTP Status Codes">
        <con:configuration><codes>200</codes></con:configuration>
      </con:assertion>
    </con:testCase>
    
    <!-- Test Case 2: Error Scenario -->
    <!-- Test Case 3: Edge Case -->
    
  </con:testSuite>
</con:soapui-project>

Generate 3-5 test scenarios including:
- Valid request with realistic data
- Invalid parameters (should return SOAP fault)
- Edge cases (boundary values, missing optional fields)
- Error conditions

Respond with ONLY the SoapUI XML. Do NOT wrap in JSON or markdown code blocks."""
        
        try:
            response = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=[{"role": "user", "content": [{"text": user_prompt}]}],
                system=[{"text": system_prompt}],
                inferenceConfig={
                    "maxTokens": 5120,  # Increased for comprehensive SOAP test suites
                    "temperature": 0.2,
                }
            )
            
            self.token_tracker.track_request(
                response=response,
                model_id=self.model_id,
                agent_name='test_generation_soap'
            )
            
            content = response['output']['message']['content'][0]['text']
            
            # Debug: Print prompt and response
            print(f"\n{'='*80}")
            print(f"TEST GENERATION AGENT - SOAP - {api.endpoint}")
            print(f"{'='*80}")
            print(f"\n[SYSTEM PROMPT]:\n{system_prompt}\n")
            print(f"\n[USER PROMPT]:\n{user_prompt[:1000]}...\n")
            print(f"\n[LLM RESPONSE]:\n{content[:2000]}...\n")
            print(f"{'='*80}\n")
            
            # Since we now request native XML, extract it directly
            # Remove markdown wrappers if present
            xml_content = content
            if '```xml' in content:
                xml_content = content.split('```xml')[1].split('```')[0]
            elif '```' in content:
                xml_content = content.split('```')[1].split('```')[0]
            
            xml_content = xml_content.strip()
            
            # Check if we got valid XML
            if xml_content.startswith('<?xml') or xml_content.startswith('<'):
                logger.info(f"test_generation_soap: Received SoapUI XML ({len(xml_content)} chars)")
                return {"soapui_xml": xml_content, "format": "xml"}
            else:
                logger.warning(f"test_generation_soap: Expected XML but got unexpected format")
                logger.debug(f"Content starts with: {content[:100]}")
                return {}
            
        except Exception as e:
            logger.warning(f"SOAP test generation failed for {api.endpoint}: {e}")
            return {}
    
    def _call_graphql_test_generation_agent(self, api: APIEndpoint, analysis: Dict[str, Any], verbose: bool) -> Dict[str, Any]:
        """Generate GraphQL test cases using Bedrock"""
        system_prompt = """You are a QA engineer creating GraphQL query/mutation tests.
Generate realistic GraphQL operations with variables and expected responses."""
        
        operation_type = 'query' if api.method == 'Query' else 'mutation'
        
        user_prompt = f"""Generate GraphQL test cases for this field:

**Field:** {api.endpoint}
**Type:** {api.method} ({operation_type})
**Analysis:**
{json.dumps(analysis, indent=2)}

Create test cases in GraphQL format. Return JSON with:
{{
  "test_cases": [
    {{
      "name": "Test case name",
      "operation": "{operation_type}",
      "query": "{operation_type} {{\\n  {api.endpoint}(param: value)\\n}}",
      "variables": {{}},
      "expected_response": {{}}
    }}
  ]
}}

Generate 3-5 test scenarios with different variable combinations.
Respond with ONLY the JSON, no other text."""
        
        try:
            response = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=[{"role": "user", "content": [{"text": user_prompt}]}],
                system=[{"text": system_prompt}],
                inferenceConfig={
                    "maxTokens": 5120,  # Increased for comprehensive GraphQL test suites
                    "temperature": 0.2,
                }
            )
            
            self.token_tracker.track_request(
                response=response,
                model_id=self.model_id,
                agent_name='test_generation_graphql'
            )
            
            content = response['output']['message']['content'][0]['text']
            tests = self._safe_extract_json(content, 'test_generation_graphql')
            
            if verbose:
                print(f"    ✓ GraphQL tests generated")
            
            return tests if tests else {}
        except Exception as e:
            logger.warning(f"GraphQL test generation failed for {api.endpoint}: {e}")
            return {}
    
    def _call_specification_agent(self, api: APIEndpoint, analysis: Dict[str, Any], verbose: bool) -> Dict[str, Any]:
        """Generate API specification using Bedrock - dispatches to type-specific methods"""
        
        # API-type specific spec generation
        if api.api_type == 'SOAP':
            return self._call_soap_specification_agent(api, analysis, verbose)
        elif api.api_type == 'GraphQL':
            return self._call_graphql_specification_agent(api, analysis, verbose)
        else:  # REST (default)
            return self._call_rest_specification_agent(api, analysis, verbose)
    
    def _call_rest_specification_agent(self, api: APIEndpoint, analysis: Dict[str, Any], verbose: bool) -> Dict[str, Any]:
        """Generate OpenAPI specification using Bedrock"""
        system_prompt = """You are an API architect creating detailed OpenAPI 3.0 specifications.
Generate comprehensive, production-ready API specifications with full schema definitions."""
        
        user_prompt = f"""Generate a complete OpenAPI 3.0 path specification for this endpoint:

**Endpoint:** {api.endpoint}
**Method:** {api.method}
**Analysis:**
{json.dumps(analysis, indent=2)}

Create a DETAILED OpenAPI 3.0 path object with:
- Summary and description
- Complete parameters (path, query, header) with schemas
- Request body schema (if POST/PUT/PATCH)
- Response schemas for multiple status codes (200, 400, 401, 404, 500)
- Examples for requests and responses
- Security requirements if applicable

Follow this structure:
{{
  "{api.endpoint}": {{
    "{api.method.lower()}": {{
      "summary": "Brief one-line summary",
      "description": "Detailed description of what this endpoint does",
      "operationId": "uniqueOperationId",
      "tags": ["category"],
      "parameters": [
        {{
          "name": "paramName",
          "in": "path|query|header",
          "required": true,
          "schema": {{"type": "string"}},
          "description": "Parameter description",
          "example": "exampleValue"
        }}
      ],
      "requestBody": {{
        "required": true,
        "content": {{
          "application/json": {{
            "schema": {{
              "type": "object",
              "required": ["field1"],
              "properties": {{
                "field1": {{"type": "string", "description": "..."}}
              }}
            }},
            "example": {{"field1": "value"}}
          }}
        }}
      }},
      "responses": {{
        "200": {{
          "description": "Success response description",
          "content": {{
            "application/json": {{
              "schema": {{
                "type": "object",
                "properties": {{
                  "status": {{"type": "string"}},
                  "data": {{"type": "object"}}
                }}
              }},
              "example": {{"status": "success", "data": {{}}}}
            }}
          }}
        }},
        "400": {{
          "description": "Bad request",
          "content": {{
            "application/json": {{
              "schema": {{
                "type": "object",
                "properties": {{
                  "error": {{"type": "string"}}
                }}
              }}
            }}
          }}
        }},
        "401": {{"description": "Unauthorized"}},
        "500": {{"description": "Internal server error"}}
      }}
    }}
  }}
}}

Respond with ONLY the JSON path object, no other text. Include all relevant fields based on the analysis."""
        
        try:
            response = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=[{"role": "user", "content": [{"text": user_prompt}]}],
                system=[{"text": system_prompt}],
                inferenceConfig={
                    "maxTokens": 8192,  # Increased for complex OpenAPI specs with detailed schemas
                    "temperature": 0.1,  # Very consistent
                }
            )
            
            # Track tokens
            self.token_tracker.track_request(
                response=response,
                model_id=self.model_id,
                agent_name='specification'
            )
            
            content = response['output']['message']['content'][0]['text']
            
            # Debug: Print prompt and response
            print(f"\n{'='*80}")
            print(f"SPECIFICATION AGENT - REST - {api.endpoint}")
            print(f"{'='*80}")
            print(f"\n[SYSTEM PROMPT]:\n{system_prompt}\n")
            print(f"\n[USER PROMPT]:\n{user_prompt[:1000]}...\n")
            print(f"\n[LLM RESPONSE]:\n{content[:2000]}...\n")
            print(f"{'='*80}\n")
            
            # Safely extract JSON
            spec = self._safe_extract_json(content, 'specification')
            
            if spec is None:
                logger.warning(f"Specification agent returned invalid JSON for {api.endpoint}")
                return {}
            
            if verbose:
                print(f"    ✓ Specification generated")
            
            return spec
        except Exception as e:
            logger.warning(f"Specification agent failed for {api.endpoint}: {e}")
            return {}
    
    def _call_soap_specification_agent(self, api: APIEndpoint, analysis: Dict[str, Any], verbose: bool) -> Dict[str, Any]:
        """Generate WSDL specification fragment using Bedrock"""
        system_prompt = """You are a SOAP/WSDL architect creating complete WSDL 1.1 definitions.
Generate production-ready WSDL with proper XSD schemas, messages, port types, bindings, and service definitions.
Return native WSDL XML format directly. Do NOT wrap in JSON."""
        
        user_prompt = f"""Generate a complete WSDL 1.1 definition for this SOAP operation:

**Operation:** {api.endpoint}
**Analysis:**
{json.dumps(analysis, indent=2)}

Create a full WSDL document with:

1. **Types section** - XSD schema with element definitions for request/response
2. **Messages** - Input and output message definitions
3. **Port Type** - Operation definition with input/output
4. **Binding** - SOAP binding with document/literal style
5. **Service** - Service endpoint definition

Use proper namespaces:
- wsdl: http://schemas.xmlsoap.org/wsdl/
- soap: http://schemas.xmlsoap.org/wsdl/soap/
- xsd: http://www.w3.org/2001/XMLSchema
- tns: (appropriate target namespace for the service)

Include WS-Addressing elements if the operation uses async callbacks.

Respond with ONLY the complete WSDL XML document. Do NOT wrap in JSON or markdown code blocks.

Example structure:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<wsdl:definitions xmlns:wsdl="http://schemas.xmlsoap.org/wsdl/" ...>
  <wsdl:types>
    <xsd:schema>...</xsd:schema>
  </wsdl:types>
  <wsdl:message>...</wsdl:message>
  <wsdl:portType>...</wsdl:portType>
  <wsdl:binding>...</wsdl:binding>
  <wsdl:service>...</wsdl:service>
</wsdl:definitions>
```"""
        
        try:
            response = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=[{"role": "user", "content": [{"text": user_prompt}]}],
                system=[{"text": system_prompt}],
                inferenceConfig={
                    "maxTokens": 8192,  # Increased for complete WSDL with multiple operations
                    "temperature": 0.1,
                }
            )
            
            self.token_tracker.track_request(
                response=response,
                model_id=self.model_id,
                agent_name='specification_soap'
            )
            
            content = response['output']['message']['content'][0]['text']
            
            # Debug: Print prompt and response
            print(f"\n{'='*80}")
            print(f"SPECIFICATION AGENT - SOAP - {api.endpoint}")
            print(f"{'='*80}")
            print(f"\n[SYSTEM PROMPT]:\n{system_prompt}\n")
            print(f"\n[USER PROMPT]:\n{user_prompt[:1000]}...\n")
            print(f"\n[LLM RESPONSE]:\n{content[:2000]}...\n")
            print(f"{'='*80}\n")
            
            if verbose:
                logger.debug(f"SOAP spec response (first 200 chars): {content[:200]}")
            
            # Check if LLM returned native WSDL XML (which is actually better!)
            if content.strip().startswith('<?xml') or '<wsdl:' in content or '<definitions' in content:
                logger.info(f"specification_soap: LLM returned native WSDL format - accepting directly")
                # Extract WSDL from markdown if present
                wsdl_content = content
                if '```xml' in content:
                    wsdl_content = content.split('```xml')[1].split('```')[0]
                elif '```' in content:
                    wsdl_content = content.split('```')[1].split('```')[0]
                
                return {
                    "wsdl_content": wsdl_content.strip(),
                    "format": "wsdl_xml",
                    "input_schema": {},
                    "output_schema": {}
                }
            
            # Try JSON extraction
            spec = self._safe_extract_json(content, 'specification_soap')
            
            if spec is None:
                logger.warning(f"SOAP specification agent returned invalid JSON for {api.endpoint}")
                logger.debug(f"Raw content: {content[:500]}")
                # Return minimal valid structure
                return {
                    "wsdl_content": f"<!-- WSDL for {api.endpoint} - generation failed -->",
                    "input_schema": {},
                    "output_schema": {}
                }
            
            if verbose:
                print(f"    ✓ WSDL specification generated")
            
            return spec
        except Exception as e:
            logger.warning(f"SOAP specification failed for {api.endpoint}: {e}")
            return {
                "wsdl_content": f"<!-- Error generating WSDL: {str(e)} -->",
                "input_schema": {},
                "output_schema": {}
            }
    
    def _call_graphql_specification_agent(self, api: APIEndpoint, analysis: Dict[str, Any], verbose: bool) -> Dict[str, Any]:
        """Generate GraphQL SDL schema using Bedrock"""
        system_prompt = """You are a GraphQL schema architect creating SDL (Schema Definition Language).
Generate proper GraphQL type definitions with fields, arguments, and return types."""
        
        operation_type = 'Query' if api.method == 'Query' else 'Mutation'
        
        user_prompt = f"""Generate GraphQL SDL for this field:

**Field:** {api.endpoint}
**Type:** {operation_type}
**Analysis:**
{json.dumps(analysis, indent=2)}

Create SDL field definition. Return JSON with:
{{
  "field_definition": "  {api.endpoint}(param: Type!): ReturnType\\n",
  "types": ["type ReturnType {{ ... }}"],
  "inputs": ["input ParamInput {{ ... }}"]
}}

Include proper GraphQL types (String, Int, Boolean, custom types).
Use ! for required fields, [...] for arrays.
Respond with ONLY the JSON, no other text."""
        
        try:
            response = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=[{"role": "user", "content": [{"text": user_prompt}]}],
                system=[{"text": system_prompt}],
                inferenceConfig={
                    "maxTokens": 8192,  # Increased for complete GraphQL schemas with types
                    "temperature": 0.1,
                }
            )
            
            self.token_tracker.track_request(
                response=response,
                model_id=self.model_id,
                agent_name='specification_graphql'
            )
            
            content = response['output']['message']['content'][0]['text']
            spec = self._safe_extract_json(content, 'specification_graphql')
            
            if verbose:
                print(f"    ✓ GraphQL schema generated")
            
            return spec if spec else {}
        except Exception as e:
            logger.warning(f"GraphQL specification failed for {api.endpoint}: {e}")
            return {}
    
    def _call_test_data_agent(self, api: APIEndpoint, analysis: Dict[str, Any], verbose: bool) -> List[Dict[str, str]]:
        """Generate test data using Bedrock"""
        
        # Use SOAP-specific prompts if available and API is SOAP
        if api.api_type == 'SOAP' and SOAP_PROMPTS_AVAILABLE:
            system_prompt = SOAP_TEST_DATA_SYSTEM_PROMPT
            user_prompt = SOAP_TEST_DATA_USER_PROMPT_TEMPLATE.format(
                endpoint=api.endpoint,
                method=api.method,
                analysis=json.dumps(analysis, indent=2)
            )
        elif api.api_type == 'SOAP':
            # Fallback SOAP prompt if templates not available - request XML directly
            system_prompt = """You are a test data specialist creating SOAP web service test data.
Return native SOAP XML envelopes directly. Do NOT wrap in JSON."""
            
            user_prompt = f"""Generate SOAP test data for operation: {api.endpoint}

**Analysis:** {json.dumps(analysis, indent=2)}

Generate 2-3 complete test cases in this XML structure:

<testSuite name="{api.endpoint} Tests">
  <testCase name="Valid request" type="valid">
    <description>Test with valid parameters</description>
    <request>
      <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/">
        <soapenv:Body>
          <{api.endpoint}>
            <!-- Parameters based on analysis -->
          </{api.endpoint}>
        </soapenv:Body>
      </soapenv:Envelope>
    </request>
    <expectedResponse>
      <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/">
        <soapenv:Body>
          <!-- Expected response -->
        </soapenv:Body>
      </soapenv:Envelope>
    </expectedResponse>
  </testCase>
</testSuite>

Return ONLY XML (no JSON, no markdown)."""
        # Use GraphQL-specific prompts if available and API is GraphQL
        elif api.api_type == 'GraphQL' and GRAPHQL_PROMPTS_AVAILABLE:
            system_prompt = GRAPHQL_TEST_DATA_SYSTEM_PROMPT
            user_prompt = GRAPHQL_TEST_DATA_USER_PROMPT_TEMPLATE.format(
                endpoint=api.endpoint,
                method=api.method,
                analysis=json.dumps(analysis, indent=2)
            )
        elif api.api_type == 'GraphQL':
            # Fallback GraphQL prompt if templates not available
            system_prompt = """You are a test data specialist creating realistic GraphQL sample data.
Generate valid GraphQL queries/mutations with proper syntax."""
            
            user_prompt = f"""Generate test data for this GraphQL field:

**Field:** {api.endpoint}
**Type:** {api.method}
**Analysis:**
{json.dumps(analysis, indent=2)}

Create test data rows for GraphQL:
{{
  "test_data": [
    {{
      "endpoint": "{api.endpoint}",
      "method": "{api.method}",
      "request_payload": "query {{ {api.endpoint} {{ field }} }}",
      "expected_response": "{{\\"data\\": {{...}}}}",
      "test_type": "example|edge_case"
    }}
  ]
}}

Generate 3-5 diverse GraphQL examples. Respond with ONLY the JSON, no other text."""
        else:
            # REST/other prompt with JSON format - Enhanced for table-driven testing
            system_prompt = """You are a test data specialist creating comprehensive test data for table-driven testing frameworks.
Generate realistic sample data with proper assertions for pytest, JUnit, and similar frameworks."""
            
            user_prompt = f"""Generate comprehensive test data for this API endpoint:

**Endpoint:** {api.endpoint}
**Method:** {api.method}
**Analysis:**
{json.dumps(analysis, indent=2)}

Create test data rows suitable for parameterized testing (pytest, JUnit, etc.):
{{
  "test_data": [
    {{
      "test_scenario": "happy_path",
      "endpoint": "{api.endpoint}",
      "method": "{api.method}",
      "headers": "{{\\"Content-Type\\": \\"application/json\\"}}",
      "request_body": "{{...}}",
      "expected_status": 200,
      "expected_fields": "field1,field2,field3",
      "expected_values": "value1,value2",
      "assertion_type": "functional"
    }}
  ]
}}

**Column meanings:**
- test_scenario: Descriptive name (e.g., happy_path, missing_auth, invalid_input)
- endpoint: API endpoint path
- method: HTTP method
- headers: JSON string of headers (escape quotes)
- request_body: JSON string of request body (escape quotes)
- expected_status: HTTP status code
- expected_fields: Comma-separated list of expected response fields
- expected_values: Comma-separated key=value pairs for specific field validations
- assertion_type: functional|security|validation|performance|edge_case

Generate 5-7 diverse test scenarios covering:
1. Happy path (valid request, 200)
2. Missing required fields (400)
3. Invalid data format (400)
4. Unauthorized (401 if auth required)
5. Edge cases (boundary values, special characters)

Respond with ONLY the JSON, no other text."""
        
        try:
            # Simple message - prompt is now clear enough
            response = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=[{"role": "user", "content": [{"text": user_prompt}]}],
                system=[{"text": system_prompt}],
                inferenceConfig={
                    "maxTokens": 8192,  # Increased for complex endpoints with 5-7 comprehensive test scenarios
                    "temperature": 0.3,  # Lower temperature for better structure compliance
                }
            )
            
            # Track tokens
            self.token_tracker.track_request(
                response=response,
                model_id=self.model_id,
                agent_name='test_data'
            )
            
            content = response['output']['message']['content'][0]['text']
            
            # Debug: Print prompt and response for inspection
            print(f"\n{'='*80}")
            print(f"TEST DATA AGENT - {api.api_type} - {api.endpoint}")
            print(f"{'='*80}")
            print(f"\n[SYSTEM PROMPT]:\n{system_prompt}\n")
            print(f"\n[USER PROMPT]:\n{user_prompt[:1000]}...\n")
            print(f"\n[LLM RESPONSE]:\n{content[:2000]}...\n")
            print(f"{'='*80}\n")
            
            if verbose:
                logger.debug(f"Test data response (first 200 chars): {content[:200]}")
            
            # Extract based on API type - SOAP can return XML, others must be JSON
            if api.api_type == 'SOAP':
                data = self._safe_extract_xml_or_json(content, 'test_data')
            else:
                # REST and GraphQL must return JSON only
                data = self._safe_extract_json(content, 'test_data')
            
            if data is None:
                logger.warning(f"Test data agent returned invalid format for {api.endpoint}")
                logger.debug(f"Raw content (first 500 chars): {content[:500]}")
                # Return minimal fallback data based on API type
                if api.api_type == 'SOAP':
                    return [{
                        "endpoint": api.endpoint,
                        "method": api.method,
                        "request_payload": f"<soapenv:Envelope><soapenv:Body><{api.endpoint}/></soapenv:Body></soapenv:Envelope>",
                        "expected_response": "<soapenv:Envelope><soapenv:Body><!-- Response --></soapenv:Body></soapenv:Envelope>",
                        "test_type": "example"
                    }]
                elif api.api_type == 'GraphQL':
                    return [{
                        "endpoint": api.endpoint,
                        "method": api.method,
                        "request_payload": f"query {{ {api.endpoint} }}",
                        "expected_response": '{"data": {}}',
                        "test_type": "example"
                    }]
                else:
                    return [{
                        "endpoint": api.endpoint,
                        "method": api.method,
                        "request_payload": "{}",
                        "expected_response": "{}",
                        "test_type": "example"
                    }]
            
            if verbose:
                print(f"    ✓ Test data generated")
            
            return data.get('test_data', [])
        except Exception as e:
            logger.warning(f"Test data agent failed for {api.endpoint}: {e}")
            return []
