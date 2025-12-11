"""Hotspot Analyzer Agent - Uses AWS Strands SDK for incremental file analysis."""

import json
import os
import boto3
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


class HotspotAnalyzerAgentStrands:
    """
    Agent that analyzes files against universal coding standards using AWS Strands SDK.
    
    Uses file_read tool for incremental access (no 8000-char truncation).
    Returns structured violations via workflow tool.
    """
    
    def __init__(
        self, 
        bedrock_runtime, 
        model_id: str, 
        prompt_path: Path,
        workspace_root: str,
        aws_profile: str = 'bedrock',
        aws_region: str = 'us-east-1'
    ):
        try:
            from strands import Agent
            from strands_tools import file_read, workflow
            from strands.models import BedrockModel
        except ImportError:
            raise ImportError("AWS Strands SDK is required for HotspotAnalyzerAgentStrands")
        
        self.bedrock_runtime = bedrock_runtime  # Keep for compatibility
        self.model_id = model_id
        self.workspace_root = Path(workspace_root)
        self.system_prompt = self._load_system_prompt(prompt_path)
        self.aws_profile = aws_profile
        self.aws_region = aws_region
        
        # Create boto3 session and set credentials (same as refactor agent)
        session = boto3.Session(profile_name=aws_profile, region_name=aws_region)
        credentials = session.get_credentials()
        
        if credentials:
            os.environ['AWS_ACCESS_KEY_ID'] = credentials.access_key
            os.environ['AWS_SECRET_ACCESS_KEY'] = credentials.secret_key
            if credentials.token:
                os.environ['AWS_SESSION_TOKEN'] = credentials.token
        os.environ['AWS_DEFAULT_REGION'] = aws_region
        os.environ['AWS_REGION'] = aws_region
        
        logger.info(f"  ✓ Analyzer credentials set from profile '{aws_profile}'")
        
        # Create BedrockModel with temperature=0.0 for deterministic output
        bedrock_model = BedrockModel(
            model_id=model_id,
            temperature=0.0,  # Keep only temperature for determinism (Claude rejects both temp + top_p)
            max_tokens=8192,
            streaming=True
        )
        
        # Create agent with ONLY file_read tool (NO workflow, NO think)
        # Agent will return text response with JSON violations
        logger.info("🔧 Creating Analyzer Agent (Strands SDK)...")
        logger.info(f"   Tools: file_read ONLY (NO think, NO workflow)")
        
        self.agent = Agent(
            model=bedrock_model,
            tools=[file_read]  # ONLY file_read - agent returns JSON as text
        )
        
        logger.info("✅ Analyzer Agent initialized (AWS Strands SDK)")
    
    def _load_system_prompt(self, prompt_path: Path) -> str:
        """Load the system prompt from file."""
        try:
            return prompt_path.read_text(encoding='utf-8')
        except Exception as e:
            logger.warning(f"Could not load system prompt: {e}")
            return self._get_default_prompt()
    
    def _get_default_prompt(self) -> str:
        """Default system prompt for hotspot analysis."""
        return """You are a code quality analyzer using AWS Strands SDK tools.

**CRITICAL INSTRUCTIONS:**

You are analyzing a file for violations of universal coding standards.

**YOUR TASK:**
1. Use file_read to read the coding standards file
2. Use file_read to read the target file
3. Identify violations
4. Return PURE JSON array - NO OTHER TEXT

**OUTPUT FORMAT - PURE JSON ONLY:**
[
  {{
    "file": "full_path",
    "location": {{"line": N, "function": "name", "class": null}},
    "severity": "high|medium|low",
    "category": "smell|coupling|duplication|security",
    "rationale": "why violates standards",
    "metrics": {{"key": value}}
  }}
]

**CRITICAL:**
- Output MUST start with [ and end with ]
- NO explanations before or after JSON
- NO markdown code blocks (no ```json)
- NO extra text
- JUST the JSON array

**WRONG (causes error):**
"I found violations:
```json
[...]
```"

**RIGHT:**
[...]

**START NOW - Return ONLY [ ... ]**"""
    
    async def analyze_file(
        self,
        file_path: str,
        file_content: str,
        standards_path: str,
        hotspot_metrics: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Analyze a single file using Strands SDK.
        
        Args:
            file_path: Path to the file being analyzed
            file_content: Content (may be used for logging, agent uses file_read)
            standards_path: Path to universal coding standards
            hotspot_metrics: Hotspot metrics (risk_score, modifications, etc.)
        
        Returns:
            List of violations
        """
        logger.info("")
        logger.info("="*80)
        logger.info("AWS STRANDS ANALYZER REQUEST")
        logger.info("="*80)
        logger.info(f"File: {file_path}")
        logger.info(f"Standards: {standards_path}")
        if hotspot_metrics:
            # Display MI as primary metric (Risk Score is deprecated)
            mi = hotspot_metrics.get('maintainability_index', 'N/A')
            mi_category = hotspot_metrics.get('mi_category', 'N/A')
            logger.info(f"Maintainability Index: {mi} ({mi_category})")
            logger.info(f"Cyclomatic Complexity: {hotspot_metrics.get('cyclomatic_complexity', 'N/A')}")
            logger.info(f"LOC: {hotspot_metrics.get('loc', 'N/A')}")
        logger.info("="*80)
        
        # Create analysis message
        message = self._create_analysis_message(
            file_path=file_path,
            standards_path=standards_path,
            hotspot_metrics=hotspot_metrics
        )
        
        try:
            logger.info("▶ Executing AWS Strands Analyzer Agent...")
            
            # Invoke agent (it will use file_read and workflow tools)
            response = self.agent(message)
            
            logger.info("✅ Analyzer complete")
            logger.info(f"Response preview: {str(response)[:200]}...")
            
            # Parse violations from response
            violations = self._parse_agent_response(response)
            logger.info(f"Found {len(violations)} violations")
            
            return violations
            
        except Exception as e:
            logger.error(f"❌ Error analyzing file: {e}", exc_info=True)
            return []
    
    def _create_analysis_message(
        self,
        file_path: str,
        standards_path: str,
        hotspot_metrics: Optional[Dict[str, Any]]
    ) -> str:
        """Create the analysis message for the agent."""
        
        # Convert to absolute paths for file_read tool
        file_abs = str((self.workspace_root / file_path).resolve())
        standards_abs = str(Path(standards_path).resolve())
        
        metrics_info = ""
        if hotspot_metrics:
            mi = hotspot_metrics.get('maintainability_index', 'N/A')
            mi_category = hotspot_metrics.get('mi_category', 'N/A')
            cc = hotspot_metrics.get('cyclomatic_complexity', 'N/A')
            loc = hotspot_metrics.get('loc', 'N/A')
            
            metrics_info = f"""
**Hotspot Context:**
- Maintainability Index: {mi} ({mi_category})
- Cyclomatic Complexity: {cc}
- Lines of Code: {loc}
- Git Modifications: {hotspot_metrics.get('modifications', 'N/A')}

**Note:** MI < 10 = Critical, 10-19 = High Risk, 20-49 = Medium, 50-100 = Good
"""
        
        # Embed system prompt in user message (Agent doesn't take system_prompt param)
        return f"""{self.system_prompt}

**Your Task:**

Analyze this file against universal coding standards and return violations.

{metrics_info}

**Files to analyze:**
1. Target file: `{file_abs}`
   (Use file_read tool to read this incrementally)

2. Coding standards: `{standards_abs}`
   (Use file_read tool to understand standards)

**Steps:**
1. file_read the coding standards
2. file_read the target file
3. Return PURE JSON array [ ... ]

**CRITICAL: Your FINAL RESPONSE must be ONLY [ ... ]. No explanations. No markdown. Just the array.**

Begin analysis now."""
    
    def _parse_agent_response(self, response: Any) -> List[Dict[str, Any]]:
        """Parse agent's response to extract violations."""
        try:
            # Response might be a string or have content attribute
            if hasattr(response, 'content'):
                response_text = response.content
            elif isinstance(response, str):
                response_text = response
            else:
                response_text = str(response)
            
            # Remove ALL text before [ and after ]
            # Agent sometimes adds explanations like "I found violations: [...]"
            start_idx = response_text.find('[')
            end_idx = response_text.rfind(']') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                # Extract JUST the array
                json_str = response_text[start_idx:end_idx]
                violations = json.loads(json_str)
                return violations if isinstance(violations, list) else []
            
            # Fallback: try removing markdown
            response_text = response_text.replace('```json', '').replace('```', '')
            start_idx = response_text.find('[')
            end_idx = response_text.rfind(']') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                violations = json.loads(json_str)
                return violations if isinstance(violations, list) else []
            
            return []
            
        except json.JSONDecodeError as e:
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                violations = json.loads(json_str)
                return violations
            
            logger.warning("No JSON found in analyzer response")
            return []
            
        except Exception as e:
            logger.error(f"Error parsing analyzer response: {e}")
            logger.error(f"Response: {str(response)[:500]}")
            return []
