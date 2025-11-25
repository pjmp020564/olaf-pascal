"""
Multi-Persona Analysis Agents - Comprehensive solution analysis from multiple perspectives

This module implements a sophisticated multi-persona analysis workflow:
1. For each repository in a solution:
   - Developer persona analyzes technical implementation
   - Tester persona analyzes test coverage and quality
   - Architect persona analyzes design and patterns
   - Business persona analyzes functional value
   - DevOps persona analyzes deployment and operations
2. Solution-level synthesis:
   - Aggregates all repo-level analyses
   - Performs holistic solution analysis
   - Generates comprehensive recommendations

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

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger
from strands_errors import ToolExecutionError, WorkflowError

logger = get_logger()


class RepositoryScanner:
    """Scans and analyzes repository structure and content"""
    
    def __init__(self):
        logger.info("RepositoryScanner initialized")
    
    def scan_repository(self, repo_path: str, repo_name: str) -> Dict[str, Any]:
        """Scan repository and extract key information"""
        logger.info(f"Scanning repository: {repo_name}")
        
        try:
            return {
                'repo_name': repo_name,
                'repo_path': repo_path,
                'structure': self._scan_structure(repo_path),
                'key_files': self._read_key_files(repo_path),
                'code_samples': self._sample_code_files(repo_path),
                'technologies': self._detect_technologies(repo_path),
                'test_files': self._find_test_files(repo_path),
                'config_files': self._find_config_files(repo_path)
            }
        except Exception as e:
            logger.error(f"Repository scan failed for {repo_name}: {e}")
            raise WorkflowError('repo_scan', str(e))
    
    def _scan_structure(self, path: str, max_depth: int = 3) -> str:
        """Scan directory structure"""
        lines = []
        
        def scan_dir(current_path: str, prefix: str = "", depth: int = 0):
            if depth > max_depth:
                return
            try:
                items = sorted(os.listdir(current_path))
                items = [i for i in items if not i.startswith('.') and 
                        i not in ['node_modules', '__pycache__', 'venv', 'dist', 'build', '.git']]
                
                for i, item in enumerate(items[:20]):
                    item_path = os.path.join(current_path, item)
                    is_last = i == len(items) - 1
                    connector = "└── " if is_last else "├── "
                    lines.append(f"{prefix}{connector}{item}")
                    
                    if os.path.isdir(item_path) and depth < max_depth:
                        extension = "    " if is_last else "│   "
                        scan_dir(item_path, prefix + extension, depth + 1)
            except PermissionError:
                pass
        
        lines.append(os.path.basename(path) + "/")
        scan_dir(path)
        return "\n".join(lines[:100])
    
    def _read_key_files(self, path: str) -> Dict[str, str]:
        """Read important configuration and documentation files"""
        key_files = {}
        important_files = [
            'README.md', 'README.rst', 'README.txt',
            'package.json', 'requirements.txt', 'pom.xml', 'build.gradle',
            'Dockerfile', 'docker-compose.yml', '.env.example',
            'setup.py', 'pyproject.toml', 'Cargo.toml', 'go.mod'
        ]
        
        for filename in important_files:
            file_path = os.path.join(path, filename)
            if os.path.exists(file_path) and os.path.isfile(file_path):
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()[:4000]
                        key_files[filename] = content
                except:
                    pass
        
        return key_files
    
    def _sample_code_files(self, path: str) -> List[Dict[str, str]]:
        """Sample actual code files"""
        samples = []
        extensions = ['.py', '.js', '.ts', '.java', '.go', '.cs', '.rb', '.php', '.cpp', '.c']
        
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv', 'dist', 'build']]
            
            for file in files:
                if any(file.endswith(ext) for ext in extensions):
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, path)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()[:2500]
                            samples.append({
                                'file': rel_path,
                                'content': content
                            })
                            
                            if len(samples) >= 12:
                                return samples
                    except:
                        pass
        
        return samples
    
    def _find_test_files(self, path: str) -> List[str]:
        """Find test files in repository"""
        test_files = []
        test_patterns = ['test_', '_test.', 'spec.', '.spec.', 'Test.java', 'Tests.cs']
        
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv']]
            
            for file in files:
                if any(pattern in file for pattern in test_patterns):
                    rel_path = os.path.relpath(os.path.join(root, file), path)
                    test_files.append(rel_path)
                    
                    if len(test_files) >= 20:
                        return test_files
        
        return test_files
    
    def _find_config_files(self, path: str) -> List[str]:
        """Find configuration files"""
        config_files = []
        config_patterns = ['.yml', '.yaml', '.json', '.xml', '.toml', '.ini', '.conf', '.config']
        
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv']]
            
            for file in files:
                if any(file.endswith(pattern) for pattern in config_patterns):
                    rel_path = os.path.relpath(os.path.join(root, file), path)
                    config_files.append(rel_path)
                    
                    if len(config_files) >= 15:
                        return config_files
        
        return config_files
    
    def _detect_technologies(self, path: str) -> Dict[str, List[str]]:
        """Detect technologies used"""
        techs = {'languages': [], 'frameworks': [], 'tools': [], 'databases': []}
        
        # Language detection
        if os.path.exists(os.path.join(path, 'package.json')):
            techs['languages'].append('JavaScript/TypeScript')
            techs['tools'].append('npm/Node.js')
        if os.path.exists(os.path.join(path, 'requirements.txt')) or \
           os.path.exists(os.path.join(path, 'setup.py')):
            techs['languages'].append('Python')
        if os.path.exists(os.path.join(path, 'pom.xml')):
            techs['languages'].append('Java')
            techs['tools'].append('Maven')
        if os.path.exists(os.path.join(path, 'go.mod')):
            techs['languages'].append('Go')
        if os.path.exists(os.path.join(path, 'Cargo.toml')):
            techs['languages'].append('Rust')
        if os.path.exists(os.path.join(path, 'Gemfile')):
            techs['languages'].append('Ruby')
        
        # Framework detection
        if os.path.exists(os.path.join(path, 'requirements.txt')):
            try:
                with open(os.path.join(path, 'requirements.txt'), 'r') as f:
                    content = f.read().lower()
                    if 'django' in content:
                        techs['frameworks'].append('Django')
                    if 'flask' in content:
                        techs['frameworks'].append('Flask')
                    if 'fastapi' in content:
                        techs['frameworks'].append('FastAPI')
            except:
                pass
        
        # Tools detection
        if os.path.exists(os.path.join(path, 'Dockerfile')):
            techs['tools'].append('Docker')
        if os.path.exists(os.path.join(path, 'docker-compose.yml')):
            techs['tools'].append('Docker Compose')
        if os.path.exists(os.path.join(path, '.github')):
            techs['tools'].append('GitHub Actions')
        
        return techs


class PersonaAnalysisAgent:
    """Analyzes repository from a specific persona perspective"""
    
    PERSONA_PROMPTS = {
        'developer': """You are a senior software developer creating onboarding documentation for new team members.

Your goal is to help new developers understand and work with this codebase effectively.

Describe in detail:
- What this repository does and its purpose in the solution
- Code structure and how it's organized
- Key components and their responsibilities
- Programming patterns and conventions used
- Important APIs, interfaces, and how to use them
- Dependencies and how they're used
- How to set up the development environment
- How to build, run, and test the code
- Common development workflows and tasks
- Where to find key functionality

Be descriptive and educational. Focus on "how it works" and "how to work with it" rather than critiques or recommendations.""",

        'tester': """You are a QA engineer creating testing documentation for new team members.

Your goal is to help new testers understand the testing approach and how to test this codebase.

Describe in detail:
- What testing strategies are used (unit, integration, e2e)
- Test frameworks and tools in place
- How tests are organized and structured
- How to run tests and interpret results
- What areas have test coverage
- Testing workflows and processes
- How to write new tests
- Integration with CI/CD
- Quality gates and checks in place

Be descriptive and educational. Focus on "how testing works" and "how to test" rather than gaps or recommendations.""",

        'architect': """You are a solution architect creating architecture documentation for new team members.

Your goal is to help new architects and developers understand the system design and architecture.

Describe in detail:
- The architectural approach and patterns used
- How components are structured and why
- System boundaries and interfaces
- How this repository fits in the larger solution
- Key design decisions and their rationale
- Technology choices and why they were made
- How scalability and performance are addressed
- Security measures in place
- Integration points and protocols

Be descriptive and educational. Focus on "how it's designed" and "why" rather than critiques or improvements.""",

        'business': """You are a business analyst creating functional documentation for new team members.

Your goal is to help new team members understand what this repository does from a business perspective.

Describe in detail:
- What business capabilities this provides
- What problems it solves for users
- Key features and functionality
- User workflows and how they work
- Business rules and logic implemented
- Data entities and what they represent
- How users interact with this system
- Business value it provides

Use clear, non-technical language. Focus on "what it does" and "how it serves the business" rather than gaps or recommendations.""",

        'devops': """You are a DevOps engineer creating operational documentation for new team members.

Your goal is to help new DevOps engineers understand how to deploy and operate this system.

Describe in detail:
- How deployment works and the process
- Infrastructure requirements and setup
- CI/CD pipelines and how they work
- Configuration management approach
- Monitoring and observability in place
- How to troubleshoot common issues
- Operational procedures and runbooks
- How to scale and maintain the system
- Environment setup and management

Be descriptive and educational. Focus on "how it operates" and "how to deploy/maintain it" rather than issues or improvements."""
    }
    
    def __init__(self, model_id: str, persona: str, profile_name: str = 'bedrock',
                 region: str = 'us-east-1', custom_prompt: Optional[str] = None):
        self.model_id = model_id
        self.persona = persona
        self.profile_name = profile_name
        self.region = region
        
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime')
            logger.info(f"PersonaAnalysisAgent initialized for {persona}")
        except Exception as e:
            raise ToolExecutionError('bedrock_init', str(e))
        
        self.system_prompt = custom_prompt or self.PERSONA_PROMPTS.get(persona, self.PERSONA_PROMPTS['developer'])
    
    def analyze_repository(self, repo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze repository from persona perspective"""
        logger.info(f"Analyzing {repo_data['repo_name']} as {self.persona}")
        start_time = time.time()
        
        try:
            # Build analysis prompt
            user_prompt = self._build_analysis_prompt(repo_data)
            
            # Call Bedrock
            response = self._call_bedrock(user_prompt)
            
            duration = time.time() - start_time
            
            return {
                'persona': self.persona,
                'repo_name': repo_data['repo_name'],
                'analysis': response,
                'metadata': {
                    'duration_seconds': round(duration, 2),
                    'timestamp': datetime.now().isoformat()
                }
            }
        except Exception as e:
            logger.error(f"Analysis failed for {repo_data['repo_name']} ({self.persona}): {e}")
            raise WorkflowError('persona_analysis', str(e))
    
    def _build_analysis_prompt(self, repo_data: Dict[str, Any]) -> str:
        """Build analysis prompt with repository data"""
        prompt_parts = [
            f"# Repository Analysis: {repo_data['repo_name']}",
            "",
            "## Repository Structure",
            repo_data['structure'],
            ""
        ]
        
        if repo_data['key_files']:
            prompt_parts.append("## Key Files")
            for filename, content in repo_data['key_files'].items():
                prompt_parts.append(f"\n### {filename}")
                prompt_parts.append(f"```\n{content[:2000]}\n```")
            prompt_parts.append("")
        
        if repo_data['code_samples']:
            prompt_parts.append("## Code Samples")
            for sample in repo_data['code_samples'][:8]:
                prompt_parts.append(f"\n### {sample['file']}")
                prompt_parts.append(f"```\n{sample['content'][:1500]}\n```")
            prompt_parts.append("")
        
        if repo_data['technologies']:
            prompt_parts.append("## Technologies Detected")
            prompt_parts.append(json.dumps(repo_data['technologies'], indent=2))
            prompt_parts.append("")
        
        if self.persona == 'tester' and repo_data['test_files']:
            prompt_parts.append("## Test Files Found")
            prompt_parts.append("\n".join(repo_data['test_files'][:15]))
            prompt_parts.append("")
        
        if self.persona == 'devops' and repo_data['config_files']:
            prompt_parts.append("## Configuration Files")
            prompt_parts.append("\n".join(repo_data['config_files'][:12]))
            prompt_parts.append("")
        
        prompt_parts.append(f"\n## Analysis Request")
        prompt_parts.append(f"Analyze this repository from the {self.persona} perspective.")
        prompt_parts.append("Provide a comprehensive analysis with specific observations and recommendations.")
        
        return "\n".join(prompt_parts)
    
    def _call_bedrock(self, user_prompt: str) -> str:
        """Call Bedrock API"""
        try:
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 8192,  # Claude Sonnet 4 max output
                "temperature": 0.3,  # Low temperature for precise technical documentation
                "system": self.system_prompt,
                "messages": [
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ]
            }
            
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
            
        except Exception as e:
            logger.error(f"Bedrock API call failed: {e}")
            raise ToolExecutionError('bedrock_invoke', str(e))


class SolutionSynthesisAgent:
    """Synthesizes all repo analyses into solution-level insights"""
    
    SYNTHESIS_PROMPT = """You are a senior technical leader creating comprehensive onboarding documentation for a multi-repository solution.

You have access to:
- Individual repository analyses from multiple personas (developer, tester, architect, business, devops)
- Repository structures and relationships

Your task is to create an executive summary that helps new team members understand:
1. What this solution does and what problems it solves
2. How the repositories work together as a cohesive system
3. The overall architecture and design approach
4. Key technologies and patterns used across the solution
5. How different roles interact with the solution
6. The business value and capabilities provided

Focus on being descriptive and educational:
- Explain the big picture and how pieces fit together
- Describe cross-repository workflows and integration points
- Highlight the solution's purpose and capabilities
- Explain the technical approach and why it works this way
- Help readers understand the solution holistically

Be comprehensive but accessible. This is onboarding documentation, not an audit or critique."""
    
    def __init__(self, model_id: str, profile_name: str = 'bedrock',
                 region: str = 'us-east-1', custom_prompt: Optional[str] = None):
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime')
            logger.info("SolutionSynthesisAgent initialized")
        except Exception as e:
            raise ToolExecutionError('bedrock_init', str(e))
        
        self.system_prompt = custom_prompt or self.SYNTHESIS_PROMPT
    
    def synthesize_solution(self, all_analyses: Dict[str, List[Dict[str, Any]]], 
                           solution_path: str, solution_overview: str) -> Dict[str, Any]:
        """Synthesize all analyses into solution-level insights"""
        logger.info("Synthesizing solution-level analysis")
        start_time = time.time()
        
        try:
            # Build synthesis prompt
            user_prompt = self._build_synthesis_prompt(all_analyses, solution_path, solution_overview)
            
            # Call Bedrock
            response = self._call_bedrock(user_prompt)
            
            duration = time.time() - start_time
            
            return {
                'synthesis': response,
                'metadata': {
                    'duration_seconds': round(duration, 2),
                    'timestamp': datetime.now().isoformat(),
                    'repositories_analyzed': len(all_analyses),
                    'total_analyses': sum(len(analyses) for analyses in all_analyses.values())
                }
            }
        except Exception as e:
            logger.error(f"Solution synthesis failed: {e}")
            raise WorkflowError('solution_synthesis', str(e))
    
    def _build_synthesis_prompt(self, all_analyses: Dict[str, List[Dict[str, Any]]], 
                                solution_path: str, solution_overview: str) -> str:
        """Build synthesis prompt with all analyses"""
        prompt_parts = [
            f"# Solution Analysis Synthesis",
            f"",
            f"**Solution Path:** {solution_path}",
            f"**Repositories:** {len(all_analyses)}",
            f"",
            "## Solution Overview",
            solution_overview,
            "",
            "---",
            ""
        ]
        
        # Group by persona
        personas = ['developer', 'tester', 'architect', 'business', 'devops']
        
        for persona in personas:
            prompt_parts.append(f"\n## {persona.upper()} PERSPECTIVE")
            prompt_parts.append("")
            
            for repo_name, analyses in all_analyses.items():
                persona_analysis = next((a for a in analyses if a['persona'] == persona), None)
                if persona_analysis:
                    prompt_parts.append(f"\n### Repository: {repo_name}")
                    # Claude Sonnet 4 supports 200K tokens input, no need to truncate aggressively
                    prompt_parts.append(persona_analysis['analysis'][:10000])
                    prompt_parts.append("")
        
        prompt_parts.append("\n## SYNTHESIS REQUEST")
        prompt_parts.append("Based on all the above analyses:")
        prompt_parts.append("1. Provide a comprehensive solution-level analysis")
        prompt_parts.append("2. Identify cross-repository patterns and issues")
        prompt_parts.append("3. Analyze integration points and dependencies")
        prompt_parts.append("4. Give strategic recommendations")
        prompt_parts.append("5. Assess overall solution quality and maturity")
        
        return "\n".join(prompt_parts)
    
    def _call_bedrock(self, user_prompt: str) -> str:
        """Call Bedrock API"""
        try:
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 8192,  # Claude Sonnet 4 max output
                "temperature": 0.7,
                "system": self.system_prompt,
                "messages": [
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ]
            }
            
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
            
        except Exception as e:
            logger.error(f"Bedrock API call failed: {e}")
            raise ToolExecutionError('bedrock_invoke', str(e))



class MultiPersonaAnalysisOrchestrator:
    """Orchestrates multi-persona analysis across multiple repositories"""
    
    def __init__(self, model_id: str, profile_name: str = 'bedrock',
                 region: str = 'us-east-1', custom_prompts: Optional[Dict[str, str]] = None):
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        self.custom_prompts = custom_prompts or {}
        
        self.scanner = RepositoryScanner()
        logger.info("MultiPersonaAnalysisOrchestrator initialized")
    
    def analyze_solution(self, solution_path: str, output_file: str) -> Dict[str, Any]:
        """Execute complete multi-persona analysis workflow"""
        logger.info(f"Starting multi-persona analysis for: {solution_path}")
        workflow_start = time.time()
        
        try:
            # Step 1: Discover repositories and get solution overview
            print("\n[1/4] Discovering repositories and analyzing solution...")
            repositories = self._discover_repositories(solution_path)
            print(f"      Found {len(repositories)} repositories")
            
            # Quick solution overview
            print(f"      Analyzing solution structure...")
            solution_overview = self._analyze_solution_overview(solution_path, repositories)
            print(f"      [OK] Solution overview complete")
            
            # Step 2: Analyze each repository from all personas
            print("\n[2/4] Analyzing repositories from multiple personas...")
            all_analyses = {}
            personas = ['developer', 'tester', 'architect', 'business', 'devops']
            
            for i, repo_info in enumerate(repositories, 1):
                repo_name = repo_info['name']
                repo_path = repo_info['path']
                
                print(f"\n      Repository {i}/{len(repositories)}: {repo_name}")
                
                # Scan repository
                print(f"        - Scanning repository structure...")
                repo_data = self.scanner.scan_repository(repo_path, repo_name)
                
                # Analyze from each persona
                repo_analyses = []
                for persona in personas:
                    print(f"        - {persona.capitalize()} analysis...", end='', flush=True)
                    
                    agent = PersonaAnalysisAgent(
                        model_id=self.model_id,
                        persona=persona,
                        profile_name=self.profile_name,
                        region=self.region,
                        custom_prompt=self.custom_prompts.get(persona)
                    )
                    
                    analysis = agent.analyze_repository(repo_data)
                    repo_analyses.append(analysis)
                    
                    print(f" [OK] ({analysis['metadata']['duration_seconds']}s)")
                
                all_analyses[repo_name] = repo_analyses
                
                # Save per-repo analysis
                self._save_repo_analysis(repo_name, repo_analyses, output_file)
            
            # Step 3: Solution-level synthesis
            print("\n[3/4] Synthesizing solution-level analysis...")
            synthesis_agent = SolutionSynthesisAgent(
                model_id=self.model_id,
                profile_name=self.profile_name,
                region=self.region,
                custom_prompt=self.custom_prompts.get('synthesis')
            )
            
            synthesis = synthesis_agent.synthesize_solution(all_analyses, solution_path, solution_overview)
            print(f"      [OK] Synthesis complete ({synthesis['metadata']['duration_seconds']}s)")
            
            # Step 4: Generate final report
            print("\n[4/4] Generating final report...")
            self._generate_final_report(
                solution_path=solution_path,
                repositories=repositories,
                all_analyses=all_analyses,
                synthesis=synthesis,
                solution_overview=solution_overview,
                output_file=output_file
            )
            
            workflow_duration = time.time() - workflow_start
            
            return {
                'success': True,
                'solution_path': solution_path,
                'output_file': output_file,
                'repositories_analyzed': len(repositories),
                'personas': personas,
                'all_analyses': all_analyses,
                'synthesis': synthesis,
                'workflow_metadata': {
                    'total_duration_seconds': round(workflow_duration, 2),
                    'timestamp': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Multi-persona analysis failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'solution_path': solution_path
            }
    
    def _discover_repositories(self, solution_path: str) -> List[Dict[str, str]]:
        """Discover all repositories in solution directory"""
        repositories = []
        
        try:
            for item in os.listdir(solution_path):
                item_path = os.path.join(solution_path, item)
                
                # Check if it's a directory and looks like a repository
                if os.path.isdir(item_path) and not item.startswith('.'):
                    # Check for common repo indicators
                    has_git = os.path.exists(os.path.join(item_path, '.git'))
                    has_code = any(
                        os.path.exists(os.path.join(item_path, f))
                        for f in ['package.json', 'requirements.txt', 'pom.xml', 'go.mod', 'Cargo.toml']
                    )
                    
                    if has_git or has_code:
                        repositories.append({
                            'name': item,
                            'path': item_path
                        })
            
            if not repositories:
                logger.warning("No repositories found, treating solution path as single repository")
                repositories.append({
                    'name': os.path.basename(solution_path),
                    'path': solution_path
                })
            
            return sorted(repositories, key=lambda x: x['name'])
            
        except Exception as e:
            logger.error(f"Repository discovery failed: {e}")
            raise WorkflowError('repo_discovery', str(e))
    
    def _analyze_solution_overview(self, solution_path: str, repositories: List[Dict[str, str]]) -> str:
        """Quick analysis of what the solution does and addresses"""
        try:
            # Scan each repo briefly
            repo_summaries = []
            for repo in repositories:
                scanner_data = self.scanner.scan_repository(repo['path'], repo['name'])
                repo_summaries.append({
                    'name': repo['name'],
                    'technologies': scanner_data['technologies'],
                    'key_files': list(scanner_data['key_files'].keys())
                })
            
            # Build overview prompt
            prompt = f"""# Solution Overview Analysis

**Solution Path:** {solution_path}
**Repositories:** {len(repositories)}

## Repositories Found:
"""
            for summary in repo_summaries:
                prompt += f"\n### {summary['name']}"
                prompt += f"\n- Technologies: {json.dumps(summary['technologies'])}"
                prompt += f"\n- Key files: {', '.join(summary['key_files'][:5])}"
                prompt += "\n"
            
            prompt += """

Based on the repositories and their technologies, provide a brief overview:
1. What does this solution do? What problem does it solve?
2. What are the main capabilities or features?
3. What type of system is this (e.g., web app, desktop app, API, microservices)?
4. How do the repositories likely work together?

IMPORTANT: Look at README files and actual code content to understand the domain.
Do NOT assume based on abbreviations alone (e.g., "fxp" could mean many things, not just "foreign exchange").
Base your analysis on actual evidence from the code and documentation.

Keep it concise (2-3 paragraphs) and high-level."""
            
            # Call Bedrock for overview
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 2000,
                "temperature": 0.3,  # Low temperature for precise technical documentation
                "messages": [{"role": "user", "content": prompt}]
            }
            
            session = boto3.Session(profile_name=self.profile_name, region_name=self.region)
            bedrock_runtime = session.client('bedrock-runtime')
            
            response = bedrock_runtime.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
            
        except Exception as e:
            logger.warning(f"Solution overview analysis failed: {e}")
            return "Solution overview not available."
    
    def _save_repo_analysis(self, repo_name: str, analyses: List[Dict[str, Any]], base_output: str):
        """Save per-repository analysis to separate file"""
        try:
            # Create output filename
            base_name = os.path.splitext(base_output)[0]
            repo_output = f"{base_name}_{repo_name}_analysis.md"
            
            with open(repo_output, 'w', encoding='utf-8') as f:
                f.write(f"# Multi-Persona Analysis: {repo_name}\n\n")
                f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write("---\n\n")
                
                for analysis in analyses:
                    persona = analysis['persona'].upper()
                    f.write(f"## {persona} PERSPECTIVE\n\n")
                    f.write(analysis['analysis'])
                    f.write("\n\n---\n\n")
            
            logger.info(f"Saved repository analysis to {repo_output}")
            
        except Exception as e:
            logger.warning(f"Failed to save repo analysis for {repo_name}: {e}")
    
    def _generate_final_report(self, solution_path: str, repositories: List[Dict[str, str]],
                              all_analyses: Dict[str, List[Dict[str, Any]]],
                              synthesis: Dict[str, Any], solution_overview: str, output_file: str):
        """Generate comprehensive final report"""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                # Header
                f.write("# Multi-Persona Solution Analysis\n\n")
                f.write(f"**Solution Path:** {solution_path}\n")
                f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"**Repositories Analyzed:** {len(repositories)}\n")
                f.write(f"**Personas:** Developer, Tester, Architect, Business, DevOps\n\n")
                f.write("---\n\n")
                
                # Solution Overview
                f.write("## WHAT THIS SOLUTION DOES\n\n")
                f.write(solution_overview)
                f.write("\n\n---\n\n")
                
                # Executive Summary (from synthesis)
                f.write("## EXECUTIVE SUMMARY - How Everything Works Together\n\n")
                f.write(synthesis['synthesis'])
                f.write("\n\n---\n\n")
                
                # Repository Overview
                f.write("## REPOSITORIES ANALYZED\n\n")
                for repo in repositories:
                    f.write(f"- **{repo['name']}**\n")
                f.write("\n---\n\n")
                
                # Per-Persona Summaries
                personas = ['developer', 'tester', 'architect', 'business', 'devops']
                persona_titles = {
                    'developer': 'DEVELOPER PERSPECTIVE - Technical Implementation',
                    'tester': 'TESTER PERSPECTIVE - Quality & Testing',
                    'architect': 'ARCHITECT PERSPECTIVE - Design & Architecture',
                    'business': 'BUSINESS PERSPECTIVE - Functional Value',
                    'devops': 'DEVOPS PERSPECTIVE - Operations & Deployment'
                }
                
                for persona in personas:
                    f.write(f"## {persona_titles[persona]}\n\n")
                    
                    for repo_name, analyses in all_analyses.items():
                        persona_analysis = next((a for a in analyses if a['persona'] == persona), None)
                        if persona_analysis:
                            f.write(f"### Repository: {repo_name}\n\n")
                            f.write(persona_analysis['analysis'])
                            f.write("\n\n")
                    
                    f.write("---\n\n")
                
                # Metadata
                f.write("## ANALYSIS METADATA\n\n")
                f.write(f"- **Total Repositories:** {len(repositories)}\n")
                f.write(f"- **Total Analyses:** {synthesis['metadata']['total_analyses']}\n")
                f.write(f"- **Synthesis Duration:** {synthesis['metadata']['duration_seconds']}s\n")
                f.write(f"- **Timestamp:** {synthesis['metadata']['timestamp']}\n\n")
                
                # Individual repo analysis files
                f.write("## DETAILED REPOSITORY ANALYSES\n\n")
                f.write("Detailed per-repository analyses have been saved to separate files:\n\n")
                base_name = os.path.splitext(output_file)[0]
                for repo in repositories:
                    repo_file = f"{base_name}_{repo['name']}_analysis.md"
                    f.write(f"- `{repo_file}` - {repo['name']} analysis\n")
                f.write("\n")
            
            logger.info(f"Final report saved to {output_file}")
            
        except Exception as e:
            logger.error(f"Failed to generate final report: {e}")
            raise WorkflowError('report_generation', str(e))
