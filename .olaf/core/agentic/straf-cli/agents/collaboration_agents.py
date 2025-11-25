"""
Collaboration Agents - Multi-agent coordination with cross-agent communication

This module demonstrates AWS Strands multi-agent patterns:
- Multiple specialized agents with different roles
- Cross-agent communication and coordination
- Shared memory and state management
- Collaborative problem-solving workflows

The collaboration workflow demonstrates:
1. Research Agent: Gathers information and context
2. Planning Agent: Creates action plans based on research
3. Execution Agent: Implements the plan
4. Review Agent: Validates and provides feedback

Requirements: 4.2, 4.3
"""

import boto3
import json
import time
from typing import Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path
import sys

# Import utilities
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger
from strands_errors import ToolExecutionError, WorkflowError

logger = get_logger()


class ResearchAgent:
    """
    Research Agent - Gathers information and context
    
    This agent is responsible for:
    - Understanding the problem domain
    - Gathering relevant information
    - Identifying key considerations
    - Providing context for other agents
    """
    
    def __init__(
        self,
        model_id: str,
        profile_name: str = 'bedrock',
        region: str = 'us-east-1',
        temperature: float = 0.7,
        custom_system_prompt: Optional[str] = None
    ):
        """Initialize the Research agent"""
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        self.temperature = temperature
        
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime')
            logger.info(f"ResearchAgent initialized with model {model_id}")
        except Exception as e:
            logger.error(f"Failed to initialize ResearchAgent: {e}")
            raise ToolExecutionError('bedrock_init', str(e))
        
        if custom_system_prompt:
            self.system_prompt = custom_system_prompt
            logger.info("Using custom system prompt for ResearchAgent")
        else:
            self.system_prompt = """You are a research specialist. Your job is to:
1. Understand the problem or task thoroughly
2. Identify key information and context needed
3. Research relevant approaches and considerations
4. Provide comprehensive background for decision-making
5. Highlight potential challenges and opportunities

Be thorough and analytical in your research."""
    
    def research(self, topic: str) -> Dict[str, Any]:
        """
        Research a topic and gather relevant information
        
        Args:
            topic: The topic or problem to research
            
        Returns:
            Dictionary containing research findings
        """
        logger.info(f"Researching topic: {topic[:100]}...")
        start_time = time.time()
        
        try:
            research_prompt = f"""Research the following topic and provide:
1. Overview and context
2. Key considerations and factors
3. Common approaches or solutions
4. Potential challenges
5. Important recommendations

Topic: {topic}

Provide detailed research findings."""
            
            messages = [
                {
                    "role": "user",
                    "content": [{"text": research_prompt}]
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
            
            output_message = response['output']['message']
            content_blocks = output_message.get('content', [])
            research_findings = ""
            for block in content_blocks:
                if 'text' in block:
                    research_findings += block['text']
            
            duration = time.time() - start_time
            logger.info(f"Research completed in {duration:.2f}s")
            
            return {
                'topic': topic,
                'findings': research_findings,
                'metadata': {
                    'agent': 'research',
                    'duration_seconds': round(duration, 2),
                    'timestamp': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Research failed: {e}", exc_info=True)
            raise WorkflowError('research', str(e))


class PlanningAgent:
    """
    Planning Agent - Creates action plans based on research
    
    This agent is responsible for:
    - Analyzing research findings
    - Creating structured action plans
    - Defining steps and priorities
    - Setting success criteria
    """
    
    def __init__(
        self,
        model_id: str,
        profile_name: str = 'bedrock',
        region: str = 'us-east-1',
        temperature: float = 0.6,
        custom_system_prompt: Optional[str] = None
    ):
        """Initialize the Planning agent"""
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        self.temperature = temperature
        
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime')
            logger.info(f"PlanningAgent initialized with model {model_id}")
        except Exception as e:
            logger.error(f"Failed to initialize PlanningAgent: {e}")
            raise ToolExecutionError('bedrock_init', str(e))
        
        if custom_system_prompt:
            self.system_prompt = custom_system_prompt
            logger.info("Using custom system prompt for PlanningAgent")
        else:
            self.system_prompt = """You are a strategic planning specialist. Your job is to:
1. Analyze research findings and context
2. Create clear, actionable plans
3. Define specific steps and priorities
4. Set measurable success criteria
5. Identify dependencies and risks

Create practical, well-structured plans."""
    
    def create_plan(self, research_results: Dict[str, Any], goal: str) -> Dict[str, Any]:
        """
        Create an action plan based on research findings
        
        Args:
            research_results: Output from ResearchAgent
            goal: The goal to achieve
            
        Returns:
            Dictionary containing the action plan
        """
        logger.info(f"Creating plan for goal: {goal[:100]}...")
        start_time = time.time()
        
        try:
            findings = research_results.get('findings', '')
            
            planning_prompt = f"""Based on the research findings, create a detailed action plan.

Goal: {goal}

Research Findings:
{findings}

Create a plan with:
1. OBJECTIVES: Clear objectives to achieve the goal
2. STEPS: Specific action steps (numbered)
3. PRIORITIES: What should be done first
4. SUCCESS CRITERIA: How to measure success
5. RISKS: Potential risks and mitigation strategies

Provide a structured, actionable plan."""
            
            messages = [
                {
                    "role": "user",
                    "content": [{"text": planning_prompt}]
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
            
            output_message = response['output']['message']
            content_blocks = output_message.get('content', [])
            plan = ""
            for block in content_blocks:
                if 'text' in block:
                    plan += block['text']
            
            duration = time.time() - start_time
            logger.info(f"Plan created in {duration:.2f}s")
            
            return {
                'goal': goal,
                'plan': plan,
                'research_used': research_results.get('topic', ''),
                'metadata': {
                    'agent': 'planning',
                    'duration_seconds': round(duration, 2),
                    'timestamp': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Planning failed: {e}", exc_info=True)
            raise WorkflowError('planning', str(e))


class ExecutionAgent:
    """
    Execution Agent - Implements the plan
    
    This agent is responsible for:
    - Following the action plan
    - Executing steps systematically
    - Tracking progress
    - Reporting results
    """
    
    def __init__(
        self,
        model_id: str,
        profile_name: str = 'bedrock',
        region: str = 'us-east-1',
        temperature: float = 0.5,
        custom_system_prompt: Optional[str] = None
    ):
        """Initialize the Execution agent"""
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        self.temperature = temperature
        
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime')
            logger.info(f"ExecutionAgent initialized with model {model_id}")
        except Exception as e:
            logger.error(f"Failed to initialize ExecutionAgent: {e}")
            raise ToolExecutionError('bedrock_init', str(e))
        
        if custom_system_prompt:
            self.system_prompt = custom_system_prompt
            logger.info("Using custom system prompt for ExecutionAgent")
        else:
            self.system_prompt = """You are an execution specialist. Your job is to:
1. Follow action plans systematically
2. Execute steps in the correct order
3. Track progress and completion
4. Document results and outcomes
5. Identify any issues during execution

Be methodical and detail-oriented in execution."""
    
    def execute(self, plan_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the action plan
        
        Args:
            plan_results: Output from PlanningAgent
            
        Returns:
            Dictionary containing execution results
        """
        logger.info("Executing plan...")
        start_time = time.time()
        
        try:
            plan = plan_results.get('plan', '')
            goal = plan_results.get('goal', '')
            
            execution_prompt = f"""Execute the following action plan and document the results.

Goal: {goal}

Action Plan:
{plan}

For each step in the plan:
1. Describe what you would do to execute it
2. Note any considerations or decisions made
3. Document the expected outcome

Provide a detailed execution report showing how each step would be completed."""
            
            messages = [
                {
                    "role": "user",
                    "content": [{"text": execution_prompt}]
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
            
            output_message = response['output']['message']
            content_blocks = output_message.get('content', [])
            execution_report = ""
            for block in content_blocks:
                if 'text' in block:
                    execution_report += block['text']
            
            duration = time.time() - start_time
            logger.info(f"Execution completed in {duration:.2f}s")
            
            return {
                'goal': goal,
                'execution_report': execution_report,
                'plan_used': plan,
                'metadata': {
                    'agent': 'execution',
                    'duration_seconds': round(duration, 2),
                    'timestamp': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Execution failed: {e}", exc_info=True)
            raise WorkflowError('execution', str(e))


class ReviewAgent:
    """
    Review Agent - Validates and provides feedback
    
    This agent is responsible for:
    - Reviewing execution results
    - Validating against success criteria
    - Identifying gaps or issues
    - Providing recommendations for improvement
    """
    
    def __init__(
        self,
        model_id: str,
        profile_name: str = 'bedrock',
        region: str = 'us-east-1',
        temperature: float = 0.6,
        custom_system_prompt: Optional[str] = None
    ):
        """Initialize the Review agent"""
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        self.temperature = temperature
        
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime')
            logger.info(f"ReviewAgent initialized with model {model_id}")
        except Exception as e:
            logger.error(f"Failed to initialize ReviewAgent: {e}")
            raise ToolExecutionError('bedrock_init', str(e))
        
        if custom_system_prompt:
            self.system_prompt = custom_system_prompt
            logger.info("Using custom system prompt for ReviewAgent")
        else:
            self.system_prompt = """You are a quality review specialist. Your job is to:
1. Review execution results thoroughly
2. Validate against success criteria
3. Identify strengths and weaknesses
4. Provide constructive feedback
5. Recommend improvements

Be objective and thorough in your reviews."""
    
    def review(
        self,
        plan_results: Dict[str, Any],
        execution_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Review execution results against the plan
        
        Args:
            plan_results: Output from PlanningAgent
            execution_results: Output from ExecutionAgent
            
        Returns:
            Dictionary containing review and feedback
        """
        logger.info("Reviewing execution results...")
        start_time = time.time()
        
        try:
            plan = plan_results.get('plan', '')
            execution_report = execution_results.get('execution_report', '')
            goal = execution_results.get('goal', '')
            
            review_prompt = f"""Review the execution results against the original plan.

Goal: {goal}

Original Plan:
{plan}

Execution Report:
{execution_report}

Provide a comprehensive review including:
1. COMPLETENESS: Were all steps addressed?
2. QUALITY: How well were steps executed?
3. SUCCESS CRITERIA: Were success criteria met?
4. GAPS: Any missing elements or issues?
5. RECOMMENDATIONS: Suggestions for improvement

Provide an objective, constructive review."""
            
            messages = [
                {
                    "role": "user",
                    "content": [{"text": review_prompt}]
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
            
            output_message = response['output']['message']
            content_blocks = output_message.get('content', [])
            review_report = ""
            for block in content_blocks:
                if 'text' in block:
                    review_report += block['text']
            
            duration = time.time() - start_time
            logger.info(f"Review completed in {duration:.2f}s")
            
            return {
                'goal': goal,
                'review_report': review_report,
                'metadata': {
                    'agent': 'review',
                    'duration_seconds': round(duration, 2),
                    'timestamp': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Review failed: {e}", exc_info=True)
            raise WorkflowError('review', str(e))


class CollaborationOrchestrator:
    """
    Orchestrator for collaborative multi-agent workflow
    
    This orchestrator manages the four-agent collaboration:
    1. Research Agent: Gathers information
    2. Planning Agent: Creates action plan
    3. Execution Agent: Implements the plan
    4. Review Agent: Validates results
    
    Demonstrates:
    - Multi-agent coordination
    - Cross-agent communication
    - Shared memory and state
    - Collaborative problem-solving
    """
    
    def __init__(
        self,
        model_id: str,
        profile_name: str = 'bedrock',
        region: str = 'us-east-1',
        custom_prompts: Optional[Dict[str, str]] = None
    ):
        """
        Initialize the orchestrator and all agents
        
        Args:
            model_id: Bedrock model ID
            profile_name: AWS profile name
            region: AWS region
            custom_prompts: Optional dict with custom prompts for each agent
        """
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        
        custom_prompts = custom_prompts or {}
        
        logger.info("Initializing collaboration workflow agents")
        self.research_agent = ResearchAgent(
            model_id, profile_name, region,
            custom_system_prompt=custom_prompts.get('research')
        )
        self.planning_agent = PlanningAgent(
            model_id, profile_name, region,
            custom_system_prompt=custom_prompts.get('planning')
        )
        self.execution_agent = ExecutionAgent(
            model_id, profile_name, region,
            custom_system_prompt=custom_prompts.get('execution')
        )
        self.review_agent = ReviewAgent(
            model_id, profile_name, region,
            custom_system_prompt=custom_prompts.get('review')
        )
        
        logger.info("Collaboration orchestrator initialized")
    
    def execute_collaboration(
        self,
        topic: str,
        goal: str
    ) -> Dict[str, Any]:
        """
        Execute the complete collaborative workflow
        
        This orchestrates all four agents:
        1. Research the topic
        2. Create an action plan
        3. Execute the plan
        4. Review the results
        
        Args:
            topic: Topic to research
            goal: Goal to achieve
            
        Returns:
            Dictionary containing results from all agents
        """
        logger.info(f"Starting collaboration workflow for: {goal}")
        workflow_start = time.time()
        
        results = {}
        
        try:
            # Stage 1: Research
            logger.info("Stage 1/4: Research")
            research_results = self.research_agent.research(topic)
            results['research'] = research_results
            logger.info("[OK] Research completed")
            
            # Stage 2: Planning
            logger.info("Stage 2/4: Planning")
            plan_results = self.planning_agent.create_plan(research_results, goal)
            results['planning'] = plan_results
            logger.info("[OK] Planning completed")
            
            # Stage 3: Execution
            logger.info("Stage 3/4: Execution")
            execution_results = self.execution_agent.execute(plan_results)
            results['execution'] = execution_results
            logger.info("[OK] Execution completed")
            
            # Stage 4: Review
            logger.info("Stage 4/4: Review")
            review_results = self.review_agent.review(plan_results, execution_results)
            results['review'] = review_results
            logger.info("[OK] Review completed")
            
            workflow_duration = time.time() - workflow_start
            
            return {
                'success': True,
                'topic': topic,
                'goal': goal,
                'results': results,
                'workflow_metadata': {
                    'total_duration_seconds': round(workflow_duration, 2),
                    'timestamp': datetime.now().isoformat()
                }
            }
            
        except WorkflowError as e:
            logger.error(f"Collaboration workflow failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'results': results
            }


def main():
    """Demonstration of collaborative multi-agent workflow"""
    print("=" * 80)
    print("Collaboration Agents Demonstration")
    print("=" * 80)
    print()
    
    # Initialize orchestrator
    print("Initializing collaboration orchestrator...")
    orchestrator = CollaborationOrchestrator(
        model_id='anthropic.claude-3-haiku-20240307-v1:0',
        region='us-east-1'
    )
    print("Orchestrator initialized")
    print()
    
    # Execute collaboration workflow
    topic = "AWS Lambda optimization strategies"
    goal = "Create a plan to optimize Lambda function performance and costs"
    
    print(f"Topic: {topic}")
    print(f"Goal: {goal}")
    print()
    print("Executing collaborative workflow...")
    print()
    
    try:
        results = orchestrator.execute_collaboration(topic, goal)
        
        if results['success']:
            print("[OK] Workflow completed successfully")
            print()
            
            # Display results from each agent
            print("-" * 80)
            print("RESEARCH FINDINGS")
            print("-" * 80)
            print(results['results']['research']['findings'][:500] + "...")
            print()
            
            print("-" * 80)
            print("ACTION PLAN")
            print("-" * 80)
            print(results['results']['planning']['plan'][:500] + "...")
            print()
            
            print("-" * 80)
            print("EXECUTION REPORT")
            print("-" * 80)
            print(results['results']['execution']['execution_report'][:500] + "...")
            print()
            
            print("-" * 80)
            print("REVIEW FEEDBACK")
            print("-" * 80)
            print(results['results']['review']['review_report'][:500] + "...")
            print()
            
            print(f"Total Duration: {results['workflow_metadata']['total_duration_seconds']}s")
        else:
            print(f"[X] Workflow failed: {results.get('error')}")
            
    except Exception as e:
        print(f"Error: {e}")
    
    print()
    print("=" * 80)


if __name__ == '__main__':
    main() 