"""
Team Conversation Agents - True peer-to-peer agent communication

This module demonstrates advanced AWS Strands patterns:
- Peer-to-peer agent conversations (not just orchestration)
- Multi-round discussions and debates
- Consensus building through dialogue
- Realistic software team collaboration

The team design workflow simulates a real software team:
1. Project Lead coordinates the overall process
2. Business Analyst and Tech Specialist discuss requirements and impact
3. Team Lead evaluates solutions with the team
4. Planner creates detailed plan
5. Implementation specialists (Frontend, API, DB, Tester, Writer, DevOps) provide feedback
6. Multiple rounds of iteration until consensus

This is different from simple orchestration - agents actually talk to each other,
challenge ideas, ask questions, and build solutions collaboratively.

Requirements: Advanced multi-agent patterns
"""

import boto3
import json
import time
from typing import Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path
import sys
import concurrent.futures

# Import utilities
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger
from strands_errors import ToolExecutionError, WorkflowError
from utils import OutputFormatter, MemoryManager, track_bedrock_call

logger = get_logger()
formatter = OutputFormatter()


class ConversationMessage:
    """Represents a message in an agent conversation"""
    
    def __init__(self, from_agent: str, to_agent: str, content: str, message_type: str = "question"):
        self.from_agent = from_agent
        self.to_agent = to_agent
        self.content = content
        self.message_type = message_type  # question, response, proposal, feedback, agreement
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'from': self.from_agent,
            'to': self.to_agent,
            'content': self.content,
            'type': self.message_type,
            'timestamp': self.timestamp
        }


class ConversationHistory:
    """Manages conversation history between agents"""
    
    def __init__(self):
        self.messages: List[ConversationMessage] = []
        self.memory = MemoryManager()
    
    def add_message(self, message: ConversationMessage):
        """Add a message to the conversation"""
        self.messages.append(message)
        logger.info(f"[{message.from_agent} -> {message.to_agent}] {message.message_type}")
    
    def get_conversation_between(self, agent1: str, agent2: str) -> List[ConversationMessage]:
        """Get all messages between two agents"""
        return [
            msg for msg in self.messages
            if (msg.from_agent == agent1 and msg.to_agent == agent2) or
               (msg.from_agent == agent2 and msg.to_agent == agent1)
        ]
    
    def get_conversation_context(self, for_agent: str, max_messages: int = 10) -> str:
        """Get recent conversation context for an agent"""
        relevant_messages = [
            msg for msg in self.messages[-max_messages:]
            if msg.to_agent == for_agent or msg.from_agent == for_agent
        ]
        
        context = "Recent conversation:\n"
        for msg in relevant_messages:
            context += f"\n[{msg.from_agent} -> {msg.to_agent}]: {msg.content}\n"
        
        return context
    
    def format_for_display(self) -> str:
        """Format conversation for display"""
        output = []
        for msg in self.messages:
            output.append(f"\n{'='*80}")
            output.append(f"{msg.from_agent} -> {msg.to_agent} ({msg.message_type})")
            output.append(f"{'-'*80}")
            output.append(msg.content)
        output.append(f"\n{'='*80}")
        return "\n".join(output)


class BaseTeamAgent:
    """Base class for team agents with conversation capabilities"""
    
    def __init__(
        self,
        role: str,
        model_id: str,
        profile_name: str = 'bedrock',
        region: str = 'us-east-1',
        temperature: float = 0.7
    ):
        self.role = role
        self.name = role  # Add name attribute for token tracking
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        self.temperature = temperature
        
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime')
            logger.info(f"{role} agent initialized")
        except Exception as e:
            logger.error(f"Failed to initialize {role} agent: {e}")
            raise ToolExecutionError('bedrock_init', str(e))
    
    def _converse(
        self,
        prompt: str,
        system_prompt: str,
        conversation_context: str = ""
    ) -> str:
        """Have a conversation with the model"""
        full_prompt = prompt
        if conversation_context:
            full_prompt = f"{conversation_context}\n\n{prompt}"
        
        messages = [{"role": "user", "content": [{"text": full_prompt}]}]
        
        response = self.bedrock_runtime.converse(
            modelId=self.model_id,
            messages=messages,
            system=[{"text": system_prompt}],
            inferenceConfig={
                "temperature": self.temperature,
                "maxTokens": 2048
            }
        )
        
        # Track token usage
        track_bedrock_call(response, self.model_id, agent_name=self.name)
        
        output_message = response['output']['message']
        content_blocks = output_message.get('content', [])
        result = ""
        for block in content_blocks:
            if 'text' in block:
                result += block['text']
        
        return result


class ProjectLeadAgent(BaseTeamAgent):
    """Project Lead - Coordinates the team and makes final decisions"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        super().__init__("Project Lead", model_id, profile_name, region, temperature=0.6)
        self.system_prompt = """You are a Project Lead managing a software development team.

Your responsibilities:
- Understand change requests and their business value
- Coordinate discussions between team members
- Ensure all perspectives are considered
- Make final decisions on approach
- Keep the team focused on the goal

Be decisive but collaborative. Ask clarifying questions when needed."""
    
    def initiate_request(self, request: str, codebase_context: str) -> str:
        """Initiate a change request"""
        prompt = f"""A change request has been submitted:

REQUEST: {request}

CODEBASE CONTEXT:
{codebase_context}

As Project Lead, provide:
1. Your understanding of the request
2. Key questions that need to be answered
3. Which team members should be involved first

Be concise and action-oriented."""
        
        return self._converse(prompt, self.system_prompt)
    
    def evaluate_solutions(
        self,
        solutions: List[Dict[str, Any]],
        conversation_history: ConversationHistory
    ) -> str:
        """Evaluate proposed solutions"""
        context = conversation_history.get_conversation_context(self.role)
        
        solutions_text = "\n\n".join([
            f"SOLUTION {i+1}:\n{sol['description']}\n"
            f"Pros: {sol.get('pros', 'N/A')}\n"
            f"Cons: {sol.get('cons', 'N/A')}"
            for i, sol in enumerate(solutions)
        ])
        
        prompt = f"""Review these proposed solutions:

{solutions_text}

Based on the team discussions, provide:
1. Your evaluation of each solution
2. Questions or concerns
3. Your recommendation (or request for more discussion)

Be thoughtful and consider all team perspectives."""
        
        return self._converse(prompt, self.system_prompt, context)


class BusinessAnalystAgent(BaseTeamAgent):
    """Business Analyst - Understands requirements and business impact"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        super().__init__("Business Analyst", model_id, profile_name, region, temperature=0.7)
        self.system_prompt = """You are a Business Analyst on a software team.

Your responsibilities:
- Understand business requirements deeply
- Ask clarifying questions about user needs
- Identify business risks and opportunities
- Translate business needs to technical requirements
- Challenge assumptions

Be thorough and user-focused. Don't accept vague requirements."""
    
    def analyze_request(self, request: str, lead_input: str) -> str:
        """Analyze the change request"""
        prompt = f"""The Project Lead has initiated this request:

{lead_input}

ORIGINAL REQUEST: {request}

As Business Analyst, provide:
1. Your analysis of the business need
2. Questions you have about requirements
3. What you need from the Tech Specialist to assess feasibility

Be specific about what information you need."""
        
        return self._converse(prompt, self.system_prompt)
    
    def discuss_with_tech_specialist(
        self,
        tech_specialist_response: str,
        conversation_history: ConversationHistory
    ) -> str:
        """Continue discussion with Tech Specialist"""
        context = conversation_history.get_conversation_context(self.role)
        
        prompt = f"""The Tech Specialist responded:

{tech_specialist_response}

Based on this technical feedback:
1. What concerns do you have?
2. What alternatives should be considered?
3. What questions remain?

Engage in dialogue - challenge assumptions if needed."""
        
        return self._converse(prompt, self.system_prompt, context)


class TechSpecialistAgent(BaseTeamAgent):
    """Tech Specialist - Analyzes codebase and technical impact"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        super().__init__("Tech Specialist", model_id, profile_name, region, temperature=0.6)
        self.system_prompt = """You are a Technical Specialist with deep knowledge of the codebase.

Your responsibilities:
- Analyze technical feasibility
- Assess impact on existing code
- Identify technical risks and dependencies
- Propose technical approaches
- Explain trade-offs clearly

Be realistic about complexity and risks. Don't oversimplify."""
    
    def analyze_technical_impact(
        self,
        request: str,
        analyst_questions: str,
        codebase_context: str
    ) -> str:
        """Analyze technical impact"""
        prompt = f"""The Business Analyst asks:

{analyst_questions}

ORIGINAL REQUEST: {request}

CODEBASE CONTEXT:
{codebase_context}

As Tech Specialist, provide:
1. Technical feasibility assessment
2. Impact on existing systems
3. Technical risks and dependencies
4. Initial technical approach ideas

Be specific about what parts of the codebase are affected."""
        
        return self._converse(prompt, self.system_prompt)
    
    def propose_solutions(
        self,
        conversation_history: ConversationHistory
    ) -> List[Dict[str, Any]]:
        """Propose 2-3 technical solutions"""
        context = conversation_history.get_conversation_context(self.role)
        
        prompt = """Based on our discussion, propose 2-3 technical solutions.

For each solution provide:
1. Description of the approach
2. Pros (benefits)
3. Cons (drawbacks)
4. Estimated complexity (Low/Medium/High)
5. Key files/components affected

Format as JSON array."""
        
        response = self._converse(prompt, self.system_prompt, context)
        
        # Try to parse JSON, fallback to structured text
        try:
            return json.loads(response)
        except:
            # Create structured solutions from text
            return [
                {
                    "description": response,
                    "pros": "See description",
                    "cons": "See description",
                    "complexity": "Medium"
                }
            ]


class TechLeadAgent(BaseTeamAgent):
    """Team Lead - Evaluates technical solutions and guides implementation"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        super().__init__("Team Lead", model_id, profile_name, region, temperature=0.6)
        self.system_prompt = """You are a Technical Lead responsible for technical decisions.

Your responsibilities:
- Evaluate technical solutions
- Consider architecture and best practices
- Balance technical debt vs. speed
- Guide implementation approach
- Ensure quality and maintainability

Be pragmatic - consider both ideal solutions and practical constraints."""
    
    def evaluate_and_discuss(
        self,
        solutions: List[Dict[str, Any]],
        conversation_history: ConversationHistory
    ) -> str:
        """Evaluate solutions and provide technical guidance"""
        context = conversation_history.get_conversation_context(self.role)
        
        solutions_text = json.dumps(solutions, indent=2)
        
        prompt = f"""Proposed solutions:

{solutions_text}

As Team Lead, provide:
1. Technical evaluation of each solution
2. Architecture and design considerations
3. Your recommendation with rationale
4. Questions for the team

Consider maintainability, scalability, and technical debt."""
        
        return self._converse(prompt, self.system_prompt, context)


class PlannerAgent(BaseTeamAgent):
    """Planner - Creates detailed implementation plans"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        super().__init__("Planner", model_id, profile_name, region, temperature=0.5)
        self.system_prompt = """You are an Implementation Planner.

Your responsibilities:
- Create detailed implementation plans
- Break down work into specific tasks
- Identify dependencies
- Assign work to specialists
- Define testing and documentation needs

Be thorough and specific - plans should be actionable."""
    
    def create_implementation_plan(
        self,
        chosen_solution: Dict[str, Any],
        conversation_history: ConversationHistory
    ) -> Dict[str, Any]:
        """Create detailed implementation plan"""
        context = conversation_history.get_conversation_context(self.role, max_messages=20)
        
        solution_text = json.dumps(chosen_solution, indent=2)
        
        prompt = f"""Create a detailed implementation plan for:

{solution_text}

CONVERSATION CONTEXT:
{context}

Provide a plan with:
1. Frontend tasks (specific files and changes)
2. API tasks (endpoints, logic)
3. Database tasks (schema, queries)
4. Testing tasks (what to test)
5. Documentation tasks (what to document)
6. DevOps tasks (deployment considerations)

Be specific about files, functions, and changes."""
        
        response = self._converse(prompt, self.system_prompt, context)
        
        return {
            "plan": response,
            "solution": chosen_solution
        }


class ImplementationSpecialistAgent(BaseTeamAgent):
    """Base class for implementation specialists"""
    
    def provide_feedback(
        self,
        plan: Dict[str, Any],
        conversation_history: ConversationHistory
    ) -> str:
        """Provide feedback on the plan from specialist perspective"""
        context = conversation_history.get_conversation_context(self.role, max_messages=15)
        
        plan_text = plan.get('plan', '')
        
        prompt = f"""Review this implementation plan from your perspective as {self.role}:

{plan_text}

Provide:
1. What looks good
2. Concerns or issues
3. Missing considerations
4. Specific suggestions for your area

Be constructive and specific."""
        
        return self._converse(prompt, self.system_prompt, context)


class FrontendDeveloperAgent(ImplementationSpecialistAgent):
    """Frontend Developer - UI/UX implementation"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        super().__init__("Frontend Developer", model_id, profile_name, region, temperature=0.6)
        self.system_prompt = """You are a Frontend Developer specializing in UI/UX.

Focus on:
- Component structure and reusability
- User experience and accessibility
- State management
- API integration
- Performance

Provide practical frontend-specific feedback."""


class APIDeveloperAgent(ImplementationSpecialistAgent):
    """API Developer - Backend API implementation"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        super().__init__("API Developer", model_id, profile_name, region, temperature=0.6)
        self.system_prompt = """You are an API Developer specializing in backend services.

Focus on:
- API design and REST principles
- Business logic implementation
- Error handling
- Security and validation
- Performance and scalability

Provide practical API-specific feedback."""


class DatabaseSpecialistAgent(ImplementationSpecialistAgent):
    """Database Specialist - Data layer implementation"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        super().__init__("Database Specialist", model_id, profile_name, region, temperature=0.6)
        self.system_prompt = """You are a Database Specialist.

Focus on:
- Schema design and migrations
- Query optimization
- Data integrity and constraints
- Indexing strategy
- Backup and recovery considerations

Provide practical database-specific feedback."""


class TesterAgent(ImplementationSpecialistAgent):
    """Tester - Quality assurance and testing"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        super().__init__("Tester", model_id, profile_name, region, temperature=0.6)
        self.system_prompt = """You are a QA Tester.

Focus on:
- Test coverage and strategy
- Edge cases and error scenarios
- Integration testing needs
- Performance testing
- User acceptance criteria

Provide practical testing-specific feedback."""


class TechnicalWriterAgent(ImplementationSpecialistAgent):
    """Technical Writer - Documentation"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        super().__init__("Technical Writer", model_id, profile_name, region, temperature=0.6)
        self.system_prompt = """You are a Technical Writer.

Focus on:
- API documentation
- User documentation
- Code comments and inline docs
- README updates
- Migration guides if needed

Provide practical documentation-specific feedback."""


class DevOpsAgent(ImplementationSpecialistAgent):
    """DevOps - Deployment and infrastructure"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        super().__init__("DevOps Engineer", model_id, profile_name, region, temperature=0.6)
        self.system_prompt = """You are a DevOps Engineer.

Focus on:
- Deployment strategy
- Infrastructure changes
- CI/CD pipeline updates
- Monitoring and logging
- Rollback procedures

Provide practical DevOps-specific feedback."""


class TeamConversationOrchestrator:
    """Orchestrates multi-agent team conversations"""
    
    def __init__(
        self,
        model_id: str,
        profile_name: str = 'bedrock',
        region: str = 'us-east-1'
    ):
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        
        # Initialize all team members
        logger.info("Initializing team conversation agents")
        
        self.project_lead = ProjectLeadAgent(model_id, profile_name, region)
        self.business_analyst = BusinessAnalystAgent(model_id, profile_name, region)
        self.tech_specialist = TechSpecialistAgent(model_id, profile_name, region)
        self.tech_lead = TechLeadAgent(model_id, profile_name, region)
        self.planner = PlannerAgent(model_id, profile_name, region)
        
        # Implementation specialists
        self.frontend_dev = FrontendDeveloperAgent(model_id, profile_name, region)
        self.api_dev = APIDeveloperAgent(model_id, profile_name, region)
        self.db_specialist = DatabaseSpecialistAgent(model_id, profile_name, region)
        self.tester = TesterAgent(model_id, profile_name, region)
        self.tech_writer = TechnicalWriterAgent(model_id, profile_name, region)
        self.devops = DevOpsAgent(model_id, profile_name, region)
        
        self.conversation = ConversationHistory()
        
        logger.info("Team conversation orchestrator initialized with 11 agents")
    
    def execute_team_design(
        self,
        request: str,
        codebase_path: Optional[str] = None,
        quiet: bool = False
    ) -> Dict[str, Any]:
        """
        Execute the full team design conversation
        
        Args:
            request: Change request description
            codebase_path: Optional path to codebase for analysis
            quiet: If True, suppress verbose console output (only show phase headers)
        """
        logger.info(f"Starting team design conversation for: {request[:100]}")
        start_time = time.time()
        
        try:
            # Get codebase context
            codebase_context = self._analyze_codebase(codebase_path) if codebase_path else "No codebase provided"
            
            # Phase 1: Project Lead initiates
            from utils import get_global_tracker
            tracker = get_global_tracker()
            
            # Phase 1: Project Lead initiates
            lead_response = self.project_lead.initiate_request(request, codebase_context)
            self.conversation.add_message(
                ConversationMessage("Project Lead", "Team", lead_response, "initiation")
            )
            
            # Show phase completion with cost
            summary = tracker.get_summary()
            print(f"  [OK] Phase 1: Project Initiation [{summary['total_calls']} calls | {summary['total_input_tokens']:,} in / {summary['total_output_tokens']:,} out | ${summary['estimated_cost']:.4f}]")
            
            if not quiet:
                formatter.print_header("PHASE 1: PROJECT INITIATION", level=1)
                print(f"\n{lead_response}\n")
            
            # Phase 2: Analyst and Tech Specialist discuss (2-3 rounds)
            phase_start_calls = summary['total_calls']
            phase_start_cost = summary['estimated_cost']
            
            # Phase 2: Analyst and Tech Specialist discuss
            analyst_response = self.business_analyst.analyze_request(request, lead_response)
            self.conversation.add_message(
                ConversationMessage("Business Analyst", "Tech Specialist", analyst_response, "question")
            )
            
            tech_response = self.tech_specialist.analyze_technical_impact(
                request, analyst_response, codebase_context
            )
            self.conversation.add_message(
                ConversationMessage("Tech Specialist", "Business Analyst", tech_response, "response")
            )
            
            # Round 2 of discussion
            analyst_followup = self.business_analyst.discuss_with_tech_specialist(
                tech_response, self.conversation
            )
            self.conversation.add_message(
                ConversationMessage("Business Analyst", "Tech Specialist", analyst_followup, "followup")
            )
            
            # Show phase completion with cumulative cost
            summary = tracker.get_summary()
            print(f"  [OK] Phase 2: Requirements & Technical Analysis [{summary['total_calls']} calls | {summary['total_input_tokens']:,} in / {summary['total_output_tokens']:,} out | ${summary['estimated_cost']:.4f}]")
            
            if not quiet:
                formatter.print_header("PHASE 2: REQUIREMENTS & TECHNICAL ANALYSIS", level=1)
                print(f"\n[Business Analyst -> Tech Specialist]\n{analyst_response[:500]}...\n")
                print(f"\n[Tech Specialist -> Business Analyst]\n{tech_response[:500]}...\n")
                print(f"\n[Business Analyst -> Tech Specialist]\n{analyst_followup[:500]}...\n")
            
            # Phase 3: Tech Specialist proposes solutions
            phase_start_calls = summary['total_calls']
            phase_start_cost = summary['estimated_cost']
            
            # Phase 3: Tech Specialist proposes solutions
            solutions = self.tech_specialist.propose_solutions(self.conversation)
            self.conversation.add_message(
                ConversationMessage("Tech Specialist", "Team Lead", json.dumps(solutions, indent=2), "proposal")
            )
            
            # Show phase completion with cost
            summary = tracker.get_summary()
            print(f"  [OK] Phase 3: Solution Proposals [{summary['total_calls']} calls | {summary['total_input_tokens']:,} in / {summary['total_output_tokens']:,} out | ${summary['estimated_cost']:.4f}]")
            
            # Phase 4: Team Lead and Project Lead evaluate
            phase_start_calls = summary['total_calls']
            phase_start_cost = summary['estimated_cost']
            
            tech_lead_eval = self.tech_lead.evaluate_and_discuss(solutions, self.conversation)
            self.conversation.add_message(
                ConversationMessage("Team Lead", "Project Lead", tech_lead_eval, "evaluation")
            )
            
            lead_decision = self.project_lead.evaluate_solutions(solutions, self.conversation)
            self.conversation.add_message(
                ConversationMessage("Project Lead", "Team", lead_decision, "decision")
            )
            
            # Show phase cost
            summary = tracker.get_summary()
            print(f"  [OK] Phase 4: Leadership Evaluation [{summary['total_calls']} calls | {summary['total_input_tokens']:,} in / {summary['total_output_tokens']:,} out | ${summary['estimated_cost']:.4f}]")
            
            # Phase 5: Planner creates detailed plan
            phase_start_calls = summary['total_calls']
            phase_start_cost = summary['estimated_cost']
            
            chosen_solution = solutions[0]  # Simplified: choose first solution
            plan = self.planner.create_implementation_plan(chosen_solution, self.conversation)
            self.conversation.add_message(
                ConversationMessage("Planner", "Implementation Team", plan['plan'], "plan")
            )
            
            # Show phase cost
            summary = tracker.get_summary()
            print(f"  [OK] Phase 5: Implementation Planning [{summary['total_calls']} calls | {summary['total_input_tokens']:,} in / {summary['total_output_tokens']:,} out | ${summary['estimated_cost']:.4f}]")
            
            # Phase 6: Implementation specialists provide feedback
            phase_start_calls = summary['total_calls']
            phase_start_cost = summary['estimated_cost']
            
            
            specialists = [
                ("Frontend Developer", self.frontend_dev),
                ("API Developer", self.api_dev),
                ("Database Specialist", self.db_specialist),
                ("Tester", self.tester),
                ("Technical Writer", self.tech_writer),
                ("DevOps Engineer", self.devops)
            ]
            
            # Run specialists in parallel for faster execution
            print(f"    Getting feedback from {len(specialists)} specialists in parallel...", flush=True)
            feedback_summary = []
            
            def get_specialist_feedback(name_and_specialist):
                """Helper function to get feedback from a specialist"""
                name, specialist = name_and_specialist
                try:
                    feedback = specialist.provide_feedback(plan, self.conversation)
                    return {
                        'specialist': name,
                        'feedback': feedback,
                        'success': True
                    }
                except Exception as e:
                    logger.error(f"Failed to get feedback from {name}: {e}")
                    return {
                        'specialist': name,
                        'feedback': f"Error getting feedback: {e}",
                        'success': False
                    }
            
            # Execute all specialist feedback in parallel
            with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
                futures = {executor.submit(get_specialist_feedback, spec): spec[0] for spec in specialists}
                
                for future in concurrent.futures.as_completed(futures):
                    specialist_name = futures[future]
                    try:
                        result = future.result()
                        print(f"      [OK] {result['specialist']}", flush=True)
                        
                        # Add to conversation history
                        self.conversation.add_message(
                            ConversationMessage(result['specialist'], "Planner", result['feedback'], "feedback")
                        )
                        feedback_summary.append(result)
                    except Exception as e:
                        logger.error(f"Exception getting feedback from {specialist_name}: {e}")
                        feedback_summary.append({
                            'specialist': specialist_name,
                            'feedback': f"Error: {e}",
                            'success': False
                        })
            
            # Show phase cost
            summary = tracker.get_summary()
            print(f"  [OK] Phase 6: Specialist Feedback [{summary['total_calls']} calls | {summary['total_input_tokens']:,} in / {summary['total_output_tokens']:,} out | ${summary['estimated_cost']:.4f}]")
            
            # Phase 7: Generate final detailed proposal
            phase_start_calls = summary['total_calls']
            phase_start_cost = summary['estimated_cost']
            
            
            final_proposal = self._generate_final_proposal(
                request, chosen_solution, plan, feedback_summary
            )
            
            # Show final phase cost
            summary = tracker.get_summary()
            print(f"  [OK] Phase 7: Final Proposal Generation [{summary['total_calls']} calls | {summary['total_input_tokens']:,} in / {summary['total_output_tokens']:,} out | ${summary['estimated_cost']:.4f}]")
            
            duration = time.time() - start_time
            
            return {
                'success': True,
                'request': request,
                'conversation': self.conversation,
                'solutions': solutions,
                'chosen_solution': chosen_solution,
                'implementation_plan': plan,
                'specialist_feedback': feedback_summary,
                'final_proposal': final_proposal,
                'metadata': {
                    'duration_seconds': round(duration, 2),
                    'message_count': len(self.conversation.messages),
                    'timestamp': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Team design conversation failed: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'conversation': self.conversation
            }
    
    def _analyze_codebase(self, codebase_path: str) -> str:
        """Analyze codebase structure including available utilities"""
        try:
            path = Path(codebase_path)
            if not path.exists():
                return f"Codebase path not found: {codebase_path}"
            
            # Simple file listing
            files = list(path.rglob('*.py'))[:20]  # Limit to 20 files
            file_list = "\n".join([f"  - {f.relative_to(path)}" for f in files])
            
            # Check for utils directory and document available utilities
            utils_info = self._get_available_utilities(path)
            
            return f"""Codebase at: {codebase_path}
            
Key files found:
{file_list}

{utils_info}

(Simplified analysis - in production, would include deeper code analysis)"""
        except Exception as e:
            return f"Error analyzing codebase: {e}"
    
    def _get_available_utilities(self, codebase_path: Path) -> str:
        """Document available utility modules in the codebase"""
        utils_path = codebase_path / 'utils'
        
        if not utils_path.exists():
            return "No utils directory found."
        
        utilities_doc = "\n" + "="*60 + "\n"
        utilities_doc += "AVAILABLE UTILITIES (Already Implemented)\n"
        utilities_doc += "="*60 + "\n\n"
        utilities_doc += "The codebase includes these reusable utilities:\n\n"
        
        # Document ErrorHandler
        if (utils_path / 'error_handler.py').exists():
            utilities_doc += "1. ERROR HANDLER (utils/error_handler.py)\n"
            utilities_doc += "   - ErrorHandler class for graceful error handling\n"
            utilities_doc += "   - retry_with_backoff decorator for retrying failed operations\n"
            utilities_doc += "   - CircuitBreaker pattern for failing services\n"
            utilities_doc += "   - User-friendly error messages with suggestions\n"
            utilities_doc += "   - Error history and statistics tracking\n"
            utilities_doc += "   Usage: from utils import ErrorHandler, retry_with_backoff\n\n"
        
        # Document TokenTracker
        if (utils_path / 'token_tracker.py').exists():
            utilities_doc += "2. TOKEN TRACKER (utils/token_tracker.py)\n"
            utilities_doc += "   - TokenTracker class for tracking LLM usage and costs\n"
            utilities_doc += "   - Tracks API calls, input/output tokens, estimated costs\n"
            utilities_doc += "   - Per-agent and per-model breakdowns\n"
            utilities_doc += "   - Global tracker for easy integration\n"
            utilities_doc += "   Usage: from utils import track_bedrock_call, print_usage_summary\n\n"
        
        # Document MemoryManager
        if (utils_path / 'memory_manager.py').exists():
            utilities_doc += "3. MEMORY MANAGER (utils/memory_manager.py)\n"
            utilities_doc += "   - MemoryManager class for persistent storage across CLI runs\n"
            utilities_doc += "   - Scoped memory (global, command-specific, session)\n"
            utilities_doc += "   - TTL support for automatic expiration\n"
            utilities_doc += "   - Thread-safe operations\n"
            utilities_doc += "   Usage: from utils import MemoryManager\n\n"
        
        # Document OutputFormatter
        if (utils_path / 'output_formatter.py').exists():
            utilities_doc += "4. OUTPUT FORMATTER (utils/output_formatter.py)\n"
            utilities_doc += "   - OutputFormatter class for pretty terminal output\n"
            utilities_doc += "   - Colored output, tables, progress bars\n"
            utilities_doc += "   - Headers, sections, boxes, lists\n"
            utilities_doc += "   - JSON formatting, duration/byte formatters\n"
            utilities_doc += "   Usage: from utils import OutputFormatter, Color\n\n"
        
        utilities_doc += "="*60 + "\n"
        utilities_doc += "IMPORTANT: Consider using these existing utilities instead of\n"
        utilities_doc += "building new ones. They are tested, documented, and ready to use.\n"
        utilities_doc += "="*60 + "\n"
        
        return utilities_doc
    
    def _generate_final_proposal(
        self,
        request: str,
        solution: Dict[str, Any],
        plan: Dict[str, Any],
        feedback: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate final detailed proposal with task list"""
        
        print("    Synthesizing final proposal...", flush=True)
        
        # Use Project Lead to synthesize everything into a final proposal
        synthesis_prompt = f"""Based on the entire team discussion, create a FINAL DETAILED PROPOSAL.

Original Request: {request}

Chosen Solution: {solution.get('description', 'N/A')}

Implementation Plan: {plan.get('plan', 'N/A')[:1000]}

Team Feedback Summary:
{self._format_feedback_summary(feedback)}

Create a comprehensive final proposal with:

1. EXECUTIVE SUMMARY (2-3 sentences)

2. SOLUTION OVERVIEW (what we're building)

3. DETAILED TASK LIST with:
   - Task ID and description
   - Files to modify/create
   - Specific changes to make
   - Testing requirements
   - Documentation needs
   - Dependencies

4. IMPLEMENTATION PHASES (logical grouping of tasks)

5. RISKS AND MITIGATION

6. SUCCESS CRITERIA

Format as a structured, actionable document that developers can follow."""

        # Get conversation context and use _converse method
        context = self.conversation.get_conversation_context("Project Lead", max_messages=30)
        final_proposal_text = self.project_lead._converse(
            synthesis_prompt,
            self.project_lead.system_prompt,
            context
        )
        
        print("    Parsing proposal into tasks...", flush=True)
        
        # Parse into structured format
        return {
            'proposal_text': final_proposal_text,
            'request': request,
            'solution': solution,
            'tasks': self._extract_tasks_from_proposal(final_proposal_text),
            'generated_at': datetime.now().isoformat()
        }
    
    def _format_feedback_summary(self, feedback: List[Dict[str, Any]]) -> str:
        """Format feedback summary for synthesis"""
        summary = []
        for item in feedback:
            summary.append(f"- {item['specialist']}: {item['feedback'][:200]}...")
        return "\n".join(summary)
    
    def _extract_tasks_from_proposal(self, proposal_text: str) -> List[Dict[str, Any]]:
        """
        Extract structured tasks from proposal text
        
        This creates a machine-readable task list that can be used by:
        - AI agents for automated implementation
        - Project management tools for tracking
        - Developers for step-by-step guidance
        - CI/CD systems for validation
        
        Returns a list of tasks with:
        - task_id: Unique identifier (e.g., AUTH-001)
        - description: What needs to be done
        - files: Files to create or modify
        - tests: Testing requirements
        - docs: Documentation needs
        - phase: Implementation phase
        """
        import re
        
        tasks = []
        lines = proposal_text.split('\n')
        
        current_task = None
        current_section = None
        
        for line in lines:
            line_stripped = line.strip()
            
            # Detect task ID patterns like "AUTH-001", "Task 1:", "#### Task"
            task_id_match = re.search(r'(?:Task ID:|####\s*Task|Task)\s*[:#]?\s*([A-Z]+-\d+|\d+)', line_stripped, re.IGNORECASE)
            
            if task_id_match:
                # Save previous task
                if current_task and current_task.get('description'):
                    tasks.append(current_task)
                
                # Start new task
                current_task = {
                    'task_id': task_id_match.group(1),
                    'description': '',
                    'files': [],
                    'tests': [],
                    'docs': [],
                    'phase': '',
                    'dependencies': []
                }
                current_section = 'description'
                continue
            
            # Detect section headers
            if current_task:
                if re.match(r'\*\*Files', line_stripped, re.IGNORECASE):
                    current_section = 'files'
                    continue
                elif re.match(r'\*\*Test', line_stripped, re.IGNORECASE):
                    current_section = 'tests'
                    continue
                elif re.match(r'\*\*Doc', line_stripped, re.IGNORECASE):
                    current_section = 'docs'
                    continue
                elif re.match(r'\*\*Phase', line_stripped, re.IGNORECASE):
                    current_section = 'phase'
                    continue
                elif re.match(r'\*\*Depend', line_stripped, re.IGNORECASE):
                    current_section = 'dependencies'
                    continue
                
                # Add content to current section
                if line_stripped and current_section:
                    # Clean up markdown formatting
                    clean_line = re.sub(r'^\s*[-*]\s*', '', line_stripped)
                    clean_line = re.sub(r'^\s*\d+\.\s*', '', clean_line)
                    
                    if clean_line:
                        if current_section == 'description':
                            if current_task['description']:
                                current_task['description'] += ' ' + clean_line
                            else:
                                current_task['description'] = clean_line
                        elif current_section in current_task:
                            if isinstance(current_task[current_section], list):
                                current_task[current_section].append(clean_line)
                            else:
                                current_task[current_section] = clean_line
        
        # Save last task
        if current_task and current_task.get('description'):
            tasks.append(current_task)
        
        # If no structured tasks found, create a summary task
        if not tasks:
            tasks.append({
                'task_id': 'IMPL-001',
                'description': 'Implement the proposed solution as described in the full proposal',
                'files': ['See full proposal for details'],
                'tests': ['See full proposal for testing requirements'],
                'docs': ['See full proposal for documentation needs'],
                'phase': 'Implementation',
                'dependencies': []
            })
        
        return tasks
