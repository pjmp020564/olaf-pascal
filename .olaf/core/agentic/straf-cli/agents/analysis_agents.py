"""
Analysis Agents - Multi-step workflow with specialized subagents

This module demonstrates AWS Strands workflow patterns with subagents:
- Parent orchestrator agent managing the workflow
- Specialized subagents for different analysis stages
- Memory passing between workflow stages
- Error handling and recovery

The analysis workflow consists of three stages:
1. Data Loader: Reads and validates input data
2. Analyzer: Processes data and extracts insights
3. Visualizer: Formats results into a report

Requirements: 4.2, 4.3
"""

import boto3
import json
import time
import os
from typing import Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path
import sys

# Import utilities
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger
from strands_errors import ToolExecutionError, WorkflowError

logger = get_logger()


class DataLoaderAgent:
    """
    Data Loader Subagent - Stage 1 of analysis workflow
    
    This subagent is responsible for:
    - Reading input files
    - Validating data format
    - Extracting key information
    - Preparing data for analysis
    
    The data loader demonstrates:
    - File I/O operations
    - Data validation
    - Error handling for missing/invalid files
    - Memory storage for next stage
    """
    
    def __init__(
        self,
        model_id: str,
        profile_name: str = 'bedrock',
        region: str = 'us-east-1',
        temperature: float = 0.5,
        custom_system_prompt: Optional[str] = None
    ):
        """
        Initialize the Data Loader agent
        
        Args:
            model_id: Bedrock model ID
            profile_name: AWS profile name
            region: AWS region for Bedrock
            temperature: Model temperature (lower for more deterministic output)
            custom_system_prompt: Optional custom system prompt (overrides default)
        """
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        self.temperature = temperature
        
        # Initialize Bedrock client
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime')
            logger.info(f"DataLoaderAgent initialized with model {model_id}")
        except Exception as e:
            logger.error(f"Failed to initialize DataLoaderAgent: {e}")
            raise ToolExecutionError('bedrock_init', str(e))
        
        # Use custom prompt if provided, otherwise use default
        if custom_system_prompt:
            self.system_prompt = custom_system_prompt
            logger.info("Using custom system prompt for DataLoaderAgent")
        else:
            self.system_prompt = """You are a data loading specialist. Your job is to:
1. Read and understand the structure of input data
2. Validate that the data is in a usable format
3. Extract key information and statistics
4. Identify any data quality issues
5. Prepare a summary for the analysis stage

Be thorough but concise in your assessment."""
    
    def load_and_validate(self, file_path: str) -> Dict[str, Any]:
        """
        Load and validate input data file
        
        This method:
        1. Reads the file from disk
        2. Uses the agent to understand the data structure
        3. Validates data quality
        4. Extracts key statistics
        5. Returns structured data for next stage
        
        Args:
            file_path: Path to input file
            
        Returns:
            Dictionary containing:
                - raw_data: The file contents
                - data_summary: Agent's summary of the data
                - statistics: Key statistics (row count, columns, etc.)
                - validation_status: 'valid' or 'invalid'
                - issues: List of any data quality issues found
                
        Raises:
            WorkflowError: If file cannot be read or is invalid
        """
        logger.info(f"Loading data from {file_path}")
        start_time = time.time()
        
        try:
            # Read the file
            if not os.path.exists(file_path):
                raise WorkflowError('data_loading', f"File not found: {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                raw_data = f.read()
            
            if not raw_data.strip():
                raise WorkflowError('data_loading', "File is empty")
            
            logger.info(f"Read {len(raw_data)} bytes from {file_path}")
            
            # Use agent to analyze the data structure
            analysis_prompt = f"""Analyze this data file and provide:
1. Data format (CSV, JSON, text, etc.)
2. Structure overview (columns, fields, etc.)
3. Key statistics (number of rows/records, data types)
4. Any data quality issues you notice
5. Overall assessment (valid/invalid for analysis)

Data content (first 2000 characters):
{raw_data[:2000]}

Provide your analysis in a structured format."""
            
            messages = [
                {
                    "role": "user",
                    "content": [{"text": analysis_prompt}]
                }
            ]
            
            response = self.bedrock_runtime.converse(
                modelId=self.model_id,
                messages=messages,
                system=[{"text": self.system_prompt}],
                inferenceConfig={
                    "temperature": self.temperature,
                    "maxTokens": 1024
                }
            )
            
            # Extract response
            output_message = response['output']['message']
            content_blocks = output_message.get('content', [])
            data_summary = ""
            for block in content_blocks:
                if 'text' in block:
                    data_summary += block['text']
            
            # Basic statistics
            lines = raw_data.split('\n')
            statistics = {
                'file_size_bytes': len(raw_data),
                'line_count': len(lines),
                'non_empty_lines': len([l for l in lines if l.strip()]),
                'file_name': os.path.basename(file_path)
            }
            
            # Determine validation status from agent response
            validation_status = 'valid'
            issues = []
            
            if 'invalid' in data_summary.lower() or 'error' in data_summary.lower():
                validation_status = 'warning'
                issues.append("Agent detected potential data quality issues")
            
            duration = time.time() - start_time
            logger.info(f"Data loaded and validated in {duration:.2f}s")
            
            return {
                'raw_data': raw_data,
                'data_summary': data_summary,
                'statistics': statistics,
                'validation_status': validation_status,
                'issues': issues,
                'metadata': {
                    'stage': 'data_loading',
                    'duration_seconds': round(duration, 2),
                    'timestamp': datetime.now().isoformat()
                }
            }
            
        except WorkflowError:
            raise
        except Exception as e:
            logger.error(f"Data loading failed: {e}", exc_info=True)
            raise WorkflowError('data_loading', str(e))


class AnalyzerAgent:
    """
    Analyzer Subagent - Stage 2 of analysis workflow
    
    This subagent is responsible for:
    - Processing the loaded data
    - Extracting insights and patterns
    - Performing analysis based on data type
    - Generating findings
    
    The analyzer demonstrates:
    - Using memory from previous stage
    - Complex reasoning with think tool
    - Structured output generation
    """
    
    def __init__(
        self,
        model_id: str,
        profile_name: str = 'bedrock',
        region: str = 'us-east-1',
        temperature: float = 0.7,
        custom_system_prompt: Optional[str] = None
    ):
        """
        Initialize the Analyzer agent
        
        Args:
            model_id: Bedrock model ID
            profile_name: AWS profile name
            region: AWS region for Bedrock
            temperature: Model temperature
            custom_system_prompt: Optional custom system prompt (overrides default)
        """
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        self.temperature = temperature
        
        # Initialize Bedrock client
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime')
            logger.info(f"AnalyzerAgent initialized with model {model_id}")
        except Exception as e:
            logger.error(f"Failed to initialize AnalyzerAgent: {e}")
            raise ToolExecutionError('bedrock_init', str(e))
        
        # Use custom prompt if provided, otherwise use default
        if custom_system_prompt:
            self.system_prompt = custom_system_prompt
            logger.info("Using custom system prompt for AnalyzerAgent")
        else:
            self.system_prompt = """You are a data analysis specialist. Your job is to:
1. Analyze data to identify patterns, trends, and insights
2. Extract key findings and important observations
3. Identify anomalies or interesting data points
4. Provide actionable insights based on the data
5. Structure your findings clearly

Be analytical and thorough. Focus on what's meaningful and actionable."""
    
    def analyze(self, loaded_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze the loaded data and extract insights
        
        This method:
        1. Receives data from the loader stage
        2. Uses the agent to perform deep analysis
        3. Extracts patterns and insights
        4. Generates structured findings
        5. Returns analysis results for visualization
        
        Args:
            loaded_data: Output from DataLoaderAgent
            
        Returns:
            Dictionary containing:
                - insights: List of key insights found
                - patterns: Identified patterns or trends
                - anomalies: Any unusual data points
                - recommendations: Actionable recommendations
                - analysis_summary: Overall analysis summary
                
        Raises:
            WorkflowError: If analysis fails
        """
        logger.info("Analyzing data")
        start_time = time.time()
        
        try:
            # Extract data from previous stage
            raw_data = loaded_data.get('raw_data', '')
            data_summary = loaded_data.get('data_summary', '')
            statistics = loaded_data.get('statistics', {})
            
            if not raw_data:
                raise WorkflowError('analysis', "No data to analyze")
            
            # Prepare analysis prompt
            analysis_prompt = f"""Analyze this data and provide detailed insights.

Data Summary from Loading Stage:
{data_summary}

Statistics:
{json.dumps(statistics, indent=2)}

Data Content (first 3000 characters):
{raw_data[:3000]}

Please provide:
1. KEY INSIGHTS: 3-5 most important findings
2. PATTERNS: Any trends or patterns you observe
3. ANOMALIES: Unusual or noteworthy data points
4. RECOMMENDATIONS: Actionable suggestions based on the data

Structure your response clearly with these sections."""
            
            messages = [
                {
                    "role": "user",
                    "content": [{"text": analysis_prompt}]
                }
            ]
            
            response = self.bedrock_runtime.converse(
                modelId=self.model_id,
                messages=messages,
                system=[{"text": self.system_prompt}],
                inferenceConfig={
                    "temperature": self.temperature,
                    "maxTokens": 2048
                }
            )
            
            # Extract response
            output_message = response['output']['message']
            content_blocks = output_message.get('content', [])
            analysis_text = ""
            for block in content_blocks:
                if 'text' in block:
                    analysis_text += block['text']
            
            # Parse the structured response
            insights = self._extract_section(analysis_text, "KEY INSIGHTS")
            patterns = self._extract_section(analysis_text, "PATTERNS")
            anomalies = self._extract_section(analysis_text, "ANOMALIES")
            recommendations = self._extract_section(analysis_text, "RECOMMENDATIONS")
            
            duration = time.time() - start_time
            logger.info(f"Analysis completed in {duration:.2f}s")
            
            return {
                'insights': insights,
                'patterns': patterns,
                'anomalies': anomalies,
                'recommendations': recommendations,
                'analysis_summary': analysis_text,
                'metadata': {
                    'stage': 'analysis',
                    'duration_seconds': round(duration, 2),
                    'timestamp': datetime.now().isoformat()
                }
            }
            
        except WorkflowError:
            raise
        except Exception as e:
            logger.error(f"Analysis failed: {e}", exc_info=True)
            raise WorkflowError('analysis', str(e))
    
    def _extract_section(self, text: str, section_name: str) -> str:
        """
        Extract a specific section from the analysis text
        
        Args:
            text: Full analysis text
            section_name: Name of section to extract
            
        Returns:
            Extracted section content
        """
        # Try to find the section
        lines = text.split('\n')
        section_content = []
        in_section = False
        
        for line in lines:
            if section_name.upper() in line.upper():
                in_section = True
                continue
            elif in_section and any(header in line.upper() for header in 
                                   ['KEY INSIGHTS', 'PATTERNS', 'ANOMALIES', 'RECOMMENDATIONS']):
                break
            elif in_section:
                section_content.append(line)
        
        return '\n'.join(section_content).strip()


class VisualizerAgent:
    """
    Visualizer Subagent - Stage 3 of analysis workflow
    
    This subagent is responsible for:
    - Formatting analysis results into a report
    - Creating human-readable output
    - Supporting multiple output formats (text, JSON, HTML)
    - Generating final deliverable
    
    The visualizer demonstrates:
    - Using memory from multiple previous stages
    - Output formatting and generation
    - Multi-format support
    """
    
    def __init__(
        self,
        model_id: str,
        profile_name: str = 'bedrock',
        region: str = 'us-east-1',
        temperature: float = 0.5,
        custom_system_prompt: Optional[str] = None
    ):
        """
        Initialize the Visualizer agent
        
        Args:
            model_id: Bedrock model ID
            profile_name: AWS profile name
            region: AWS region for Bedrock
            temperature: Model temperature (lower for consistent formatting)
            custom_system_prompt: Optional custom system prompt (overrides default)
        """
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        self.temperature = temperature
        
        # Initialize Bedrock client
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime')
            logger.info(f"VisualizerAgent initialized with model {model_id}")
        except Exception as e:
            logger.error(f"Failed to initialize VisualizerAgent: {e}")
            raise ToolExecutionError('bedrock_init', str(e))
        
        # Use custom prompt if provided, otherwise use default
        if custom_system_prompt:
            self.system_prompt = custom_system_prompt
            logger.info("Using custom system prompt for VisualizerAgent")
        else:
            self.system_prompt = """You are a report generation specialist. Your job is to:
1. Take analysis results and format them into clear, professional reports
2. Organize information logically
3. Use appropriate formatting for readability
4. Highlight key findings prominently
5. Create actionable summaries

Make reports clear, concise, and professional."""
    
    def generate_report(
        self,
        loaded_data: Dict[str, Any],
        analysis_results: Dict[str, Any],
        output_format: str = 'text'
    ) -> Dict[str, Any]:
        """
        Generate formatted report from analysis results
        
        This method:
        1. Receives data from loader and analyzer stages
        2. Uses the agent to format results professionally
        3. Generates report in requested format
        4. Returns formatted report
        
        Args:
            loaded_data: Output from DataLoaderAgent
            analysis_results: Output from AnalyzerAgent
            output_format: 'text', 'json', or 'html'
            
        Returns:
            Dictionary containing:
                - report: Formatted report content
                - format: Output format used
                - summary: Executive summary
                
        Raises:
            WorkflowError: If report generation fails
        """
        logger.info(f"Generating {output_format} report")
        start_time = time.time()
        
        try:
            # Generate report based on format
            if output_format == 'json':
                report = self._generate_json_report(loaded_data, analysis_results)
            elif output_format == 'html':
                report = self._generate_html_report(loaded_data, analysis_results)
            else:  # text
                report = self._generate_text_report(loaded_data, analysis_results)
            
            # Generate executive summary
            summary = self._generate_summary(analysis_results)
            
            duration = time.time() - start_time
            logger.info(f"Report generated in {duration:.2f}s")
            
            return {
                'report': report,
                'format': output_format,
                'summary': summary,
                'metadata': {
                    'stage': 'visualization',
                    'duration_seconds': round(duration, 2),
                    'timestamp': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Report generation failed: {e}", exc_info=True)
            raise WorkflowError('visualization', str(e))
    
    def _generate_text_report(
        self,
        loaded_data: Dict[str, Any],
        analysis_results: Dict[str, Any]
    ) -> str:
        """Generate text format report"""
        
        statistics = loaded_data.get('statistics', {})
        
        report_lines = [
            "=" * 80,
            "DATA ANALYSIS REPORT",
            "=" * 80,
            "",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"File: {statistics.get('file_name', 'N/A')}",
            "",
            "-" * 80,
            "DATA SUMMARY",
            "-" * 80,
            loaded_data.get('data_summary', 'No summary available'),
            "",
            "-" * 80,
            "STATISTICS",
            "-" * 80,
            f"File Size: {statistics.get('file_size_bytes', 0)} bytes",
            f"Total Lines: {statistics.get('line_count', 0)}",
            f"Non-Empty Lines: {statistics.get('non_empty_lines', 0)}",
            "",
            "-" * 80,
            "KEY INSIGHTS",
            "-" * 80,
            analysis_results.get('insights', 'No insights available'),
            "",
            "-" * 80,
            "PATTERNS",
            "-" * 80,
            analysis_results.get('patterns', 'No patterns identified'),
            "",
            "-" * 80,
            "ANOMALIES",
            "-" * 80,
            analysis_results.get('anomalies', 'No anomalies detected'),
            "",
            "-" * 80,
            "RECOMMENDATIONS",
            "-" * 80,
            analysis_results.get('recommendations', 'No recommendations available'),
            "",
            "=" * 80,
            "END OF REPORT",
            "=" * 80
        ]
        
        return '\n'.join(report_lines)
    
    def _generate_json_report(
        self,
        loaded_data: Dict[str, Any],
        analysis_results: Dict[str, Any]
    ) -> str:
        """Generate JSON format report"""
        
        report_data = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'file_name': loaded_data.get('statistics', {}).get('file_name', 'N/A'),
                'format': 'json'
            },
            'data_summary': {
                'summary': loaded_data.get('data_summary', ''),
                'statistics': loaded_data.get('statistics', {}),
                'validation_status': loaded_data.get('validation_status', 'unknown')
            },
            'analysis': {
                'insights': analysis_results.get('insights', ''),
                'patterns': analysis_results.get('patterns', ''),
                'anomalies': analysis_results.get('anomalies', ''),
                'recommendations': analysis_results.get('recommendations', '')
            }
        }
        
        return json.dumps(report_data, indent=2)
    
    def _generate_html_report(
        self,
        loaded_data: Dict[str, Any],
        analysis_results: Dict[str, Any]
    ) -> str:
        """Generate HTML format report"""
        
        statistics = loaded_data.get('statistics', {})
        
        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Data Analysis Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1 {{ color: #333; border-bottom: 3px solid #007bff; padding-bottom: 10px; }}
        h2 {{ color: #555; border-bottom: 1px solid #ddd; padding-bottom: 5px; margin-top: 30px; }}
        .metadata {{ background: #f8f9fa; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
        .section {{ margin-bottom: 30px; }}
        .statistics {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; }}
        .stat-box {{ background: #e9ecef; padding: 15px; border-radius: 5px; }}
        pre {{ background: #f8f9fa; padding: 15px; border-radius: 5px; overflow-x: auto; }}
    </style>
</head>
<body>
    <h1>Data Analysis Report</h1>
    
    <div class="metadata">
        <strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br>
        <strong>File:</strong> {statistics.get('file_name', 'N/A')}
    </div>
    
    <div class="section">
        <h2>Data Summary</h2>
        <pre>{loaded_data.get('data_summary', 'No summary available')}</pre>
    </div>
    
    <div class="section">
        <h2>Statistics</h2>
        <div class="statistics">
            <div class="stat-box">
                <strong>File Size</strong><br>
                {statistics.get('file_size_bytes', 0)} bytes
            </div>
            <div class="stat-box">
                <strong>Total Lines</strong><br>
                {statistics.get('line_count', 0)}
            </div>
            <div class="stat-box">
                <strong>Non-Empty Lines</strong><br>
                {statistics.get('non_empty_lines', 0)}
            </div>
        </div>
    </div>
    
    <div class="section">
        <h2>Key Insights</h2>
        <pre>{analysis_results.get('insights', 'No insights available')}</pre>
    </div>
    
    <div class="section">
        <h2>Patterns</h2>
        <pre>{analysis_results.get('patterns', 'No patterns identified')}</pre>
    </div>
    
    <div class="section">
        <h2>Anomalies</h2>
        <pre>{analysis_results.get('anomalies', 'No anomalies detected')}</pre>
    </div>
    
    <div class="section">
        <h2>Recommendations</h2>
        <pre>{analysis_results.get('recommendations', 'No recommendations available')}</pre>
    </div>
</body>
</html>"""
        
        return html
    
    def _generate_summary(self, analysis_results: Dict[str, Any]) -> str:
        """Generate executive summary"""
        
        insights = analysis_results.get('insights', '')
        recommendations = analysis_results.get('recommendations', '')
        
        # Extract first insight and recommendation for summary
        first_insight = insights.split('\n')[0] if insights else "No key insights"
        first_recommendation = recommendations.split('\n')[0] if recommendations else "No recommendations"
        
        return f"Key Finding: {first_insight}\nTop Recommendation: {first_recommendation}"


class AnalysisOrchestrator:
    """
    Orchestrator for the analysis workflow
    
    This orchestrator manages the three-stage analysis workflow:
    1. Data Loading (DataLoaderAgent)
    2. Analysis (AnalyzerAgent)
    3. Visualization (VisualizerAgent)
    
    It demonstrates:
    - Workflow orchestration
    - Memory passing between stages
    - Error handling and recovery
    - Progress tracking
    """
    
    def __init__(
        self,
        model_id: str,
        profile_name: str = 'bedrock',
        region: str = 'us-east-1',
        custom_prompts: Optional[Dict[str, str]] = None
    ):
        """
        Initialize the orchestrator and all subagents
        
        Args:
            model_id: Bedrock model ID to use for all agents
            profile_name: AWS profile name
            region: AWS region for Bedrock
            custom_prompts: Optional dict with custom prompts:
                {
                    'data_loader': 'custom system prompt for data loader',
                    'analyzer': 'custom system prompt for analyzer',
                    'visualizer': 'custom system prompt for visualizer'
                }
        """
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        
        # Extract custom prompts if provided
        custom_prompts = custom_prompts or {}
        loader_prompt = custom_prompts.get('data_loader')
        analyzer_prompt = custom_prompts.get('analyzer')
        visualizer_prompt = custom_prompts.get('visualizer')
        
        # Initialize all subagents with optional custom prompts
        logger.info("Initializing analysis workflow subagents")
        self.data_loader = DataLoaderAgent(
            model_id, profile_name, region, 
            temperature=0.5,
            custom_system_prompt=loader_prompt
        )
        self.analyzer = AnalyzerAgent(
            model_id, profile_name, region, 
            temperature=0.7,
            custom_system_prompt=analyzer_prompt
        )
        self.visualizer = VisualizerAgent(
            model_id, profile_name, region, 
            temperature=0.5,
            custom_system_prompt=visualizer_prompt
        )
        
        logger.info("Analysis orchestrator initialized")
    
    def execute_workflow(
        self,
        input_file: str,
        output_file: str,
        output_format: str = 'text'
    ) -> Dict[str, Any]:
        """
        Execute the complete analysis workflow
        
        This method orchestrates all three stages:
        1. Load and validate data
        2. Analyze data for insights
        3. Generate formatted report
        
        Memory is passed between stages to maintain context.
        
        Args:
            input_file: Path to input data file
            output_file: Path for output report
            output_format: 'text', 'json', or 'html'
            
        Returns:
            Dictionary containing:
                - success: True if workflow completed
                - output_file: Path to generated report
                - summary: Executive summary
                - stages: Results from each stage
                
        Raises:
            WorkflowError: If any stage fails
        """
        logger.info(f"Starting analysis workflow for {input_file}")
        workflow_start = time.time()
        
        stages_results = {}
        
        try:
            # Stage 1: Data Loading
            logger.info("Stage 1/3: Loading and validating data")
            loaded_data = self.data_loader.load_and_validate(input_file)
            stages_results['data_loading'] = loaded_data
            logger.info(f"[OK] Data loading completed - Status: {loaded_data['validation_status']}")
            
            # Stage 2: Analysis
            logger.info("Stage 2/3: Analyzing data")
            analysis_results = self.analyzer.analyze(loaded_data)
            stages_results['analysis'] = analysis_results
            logger.info("[OK] Analysis completed")
            
            # Stage 3: Visualization
            logger.info("Stage 3/3: Generating report")
            visualization_results = self.visualizer.generate_report(
                loaded_data,
                analysis_results,
                output_format
            )
            stages_results['visualization'] = visualization_results
            logger.info("[OK] Report generation completed")
            
            # Write report to file
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(visualization_results['report'])
            
            logger.info(f"Report written to {output_file}")
            
            workflow_duration = time.time() - workflow_start
            logger.info(f"Workflow completed successfully in {workflow_duration:.2f}s")
            
            return {
                'success': True,
                'output_file': output_file,
                'summary': visualization_results['summary'],
                'stages': stages_results,
                'metadata': {
                    'total_duration_seconds': round(workflow_duration, 2),
                    'input_file': input_file,
                    'output_format': output_format,
                    'timestamp': datetime.now().isoformat()
                }
            }
            
        except WorkflowError as e:
            logger.error(f"Workflow failed at stage: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected workflow error: {e}", exc_info=True)
            raise WorkflowError('orchestration', str(e))


def main():
    """
    Demonstration of the analysis workflow
    
    This shows how to:
    1. Initialize the orchestrator
    2. Execute the multi-stage workflow
    3. Handle results
    """
    print("=" * 80)
    print("Analysis Workflow Demonstration")
    print("=" * 80)
    print()
    
    # Create a sample data file for testing
    sample_file = "sample_data.txt"
    with open(sample_file, 'w') as f:
        f.write("""Product Sales Data - Q4 2024

Product A: 1250 units, $125,000 revenue
Product B: 890 units, $67,200 revenue
Product C: 2100 units, $189,000 revenue
Product D: 450 units, $36,000 revenue

Total Revenue: $417,200
Average Unit Price: $88.72
Best Seller: Product C
Lowest Performer: Product D

Notes:
- Product C showed 35% growth over Q3
- Product D declined 15% from previous quarter
- Overall revenue up 12% year-over-year
""")
    
    print(f"Created sample data file: {sample_file}")
    print()
    
    # Initialize orchestrator
    print("Initializing analysis orchestrator...")
    orchestrator = AnalysisOrchestrator(
        model_id='anthropic.claude-3-haiku-20240307-v1:0',
        region='us-east-1'
    )
    print("Orchestrator initialized")
    print()
    
    # Execute workflow
    print("-" * 80)
    print("Executing Analysis Workflow")
    print("-" * 80)
    
    try:
        result = orchestrator.execute_workflow(
            input_file=sample_file,
            output_file='analysis_report.txt',
            output_format='text'
        )
        
        print()
        print("[OK] Workflow completed successfully!")
        print()
        print("Summary:")
        print(result['summary'])
        print()
        print(f"Full report saved to: {result['output_file']}")
        print(f"Total duration: {result['metadata']['total_duration_seconds']}s")
        
    except Exception as e:
        print(f"[X] Workflow failed: {e}")
    
    print()
    print("=" * 80)


if __name__ == '__main__':
    main()
