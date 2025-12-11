"""Remediation Planner Agent - Routes violations to LLM or LSP strategies."""

import json
import os
import boto3
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


class RemediationPlannerAgentStrands:
    """
    Agent that plans remediation strategies for violations.
    
    Routes violations to LLM vs LSP execution.
    Determines batching strategy (single vs batch).
    Prioritizes violations by severity and impact.
    """
    
    # LSP-capable actions (PUBLIC API changes - need dependency analysis)
    LSP_ACTIONS = {
        'rename',                   # Rename PUBLIC exports (find all imports)
        'find_unused',              # Remove unused PUBLIC exports (verify no usages)
        'extract_constant_public'   # Extract to PUBLIC/SHARED constant (update importers)
    }
    
    # LLM-capable actions (INTERNAL changes - no external API impact)
    LLM_ACTIONS = {
        'extract_method',           # Extract PRIVATE helper functions
        'split_file',               # Split preserving PUBLIC API via re-exports
        'reduce_nesting',           # Flatten internal logic
        'inject_dependency',        # Refactor internal dependencies
        'split_class',              # Split class preserving PUBLIC interface
        'extract_config',           # Extract config to helpers, re-export
        'extract_constant_private', # Extract to INTERNAL/PRIVATE constant (same file)
        'deprecate_api'             # Add new API, keep old (backward compatible)
    }
    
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
            raise ImportError("AWS Strands SDK is required for RemediationPlannerAgentStrands")
        
        self.bedrock_runtime = bedrock_runtime
        self.model_id = model_id
        self.workspace_root = Path(workspace_root)
        self.system_prompt = self._load_system_prompt(prompt_path)
        self.aws_profile = aws_profile
        self.aws_region = aws_region
        
        # Create boto3 session and set credentials
        session = boto3.Session(profile_name=aws_profile, region_name=aws_region)
        credentials = session.get_credentials()
        
        if credentials:
            os.environ['AWS_ACCESS_KEY_ID'] = credentials.access_key
            os.environ['AWS_SECRET_ACCESS_KEY'] = credentials.secret_key
            if credentials.token:
                os.environ['AWS_SESSION_TOKEN'] = credentials.token
            logger.info(f"  ✓ Planner credentials set from profile '{aws_profile}'")
        
        # Initialize Bedrock runtime for Strands
        from botocore.config import Config
        config = Config(
            region_name=aws_region,
            retries={'max_attempts': 3, 'mode': 'adaptive'}
        )
        # Set AWS credentials in environment for BedrockModel
        if credentials:
            os.environ['AWS_ACCESS_KEY_ID'] = credentials.access_key
            os.environ['AWS_SECRET_ACCESS_KEY'] = credentials.secret_key
            if credentials.token:
                os.environ['AWS_SESSION_TOKEN'] = credentials.token
        os.environ['AWS_DEFAULT_REGION'] = aws_region
        os.environ['AWS_REGION'] = aws_region
        
        # Create Bedrock model (uses environment credentials)
        # temperature=0.0 for maximum determinism in plan generation
        bedrock_model = BedrockModel(
            model_id=model_id,
            temperature=0.0,  # Keep only temperature for determinism (Claude rejects both temp + top_p)
            max_tokens=8000
        )
        
        # Initialize Agent with file_read and workflow tools
        logger.info("🔧 Creating Planner Agent (Strands SDK)...")
        logger.info("   Tools: file_read + workflow")
        
        self.agent = Agent(
            model=bedrock_model,
            tools=[file_read, workflow]
        )
        
        logger.info("✅ Planner Agent initialized (AWS Strands SDK)")
    
    def _load_system_prompt(self, prompt_path: Path) -> str:
        """Load system prompt from file."""
        if not prompt_path.exists():
            raise FileNotFoundError(f"Prompt file not found: {prompt_path}")
        return prompt_path.read_text(encoding='utf-8')
    
    async def plan_remediations(
        self,
        violations: List[Dict[str, Any]],
        file_path: str,
        file_size_lines: int,
        hotspot_metrics: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Plan remediation strategies for violations.
        
        Args:
            violations: List of violations from analyzer
            file_path: Target file path
            file_size_lines: Number of lines in file
            hotspot_metrics: Risk score, modifications, etc.
            
        Returns:
            {
                "remediation_plans": [
                    {
                        "violation": {...},
                        "strategy": "llm|lsp",
                        "batching": "single|batch",
                        "priority": 1-10,
                        "action": "extract_method|split_file|...",
                        "complexity": "low|medium|high",
                        "estimated_effort": "2 min",
                        "steps": ["step1", "step2"],
                        "requires_tools": ["editor", "workflow"]
                    }
                ],
                "summary": {
                    "total": 12,
                    "auto_refactorable": 8,
                    "report_only": 4,
                    "lsp_routable": 2,
                    "llm_routable": 6
                }
            }
        """
        logger.info("")
        logger.info("=" * 80)
        logger.info("AWS STRANDS PLANNER REQUEST")
        logger.info("=" * 80)
        logger.info(f"File: {file_path}")
        logger.info(f"Violations: {len(violations)}")
        logger.info(f"File Size: {file_size_lines} lines")
        logger.info(f"Risk Score: {hotspot_metrics.get('risk_score', 0)}")
        logger.info("=" * 80)
        
        # Build user prompt (embed system prompt in message)
        full_prompt = f"""{self.system_prompt}

---

**USER REQUEST:**

Analyze these violations and create remediation plans.

**INPUT:**
```json
{{
  "violations": {json.dumps(violations, indent=2)},
  "file_path": "{file_path}",
  "file_size_lines": {file_size_lines},
  "hotspot_metrics": {json.dumps(hotspot_metrics, indent=2)}
}}
```

**YOUR TASK:**
1. For each violation, determine:
   - Can it be auto-refactored? (vs report-only)
   - Which strategy? (LSP vs LLM)
   - Batching approach? (single vs batch)
   - Priority? (1-10 based on severity + impact)
   - Action type? (extract_method, split_file, etc.)
   
2. Generate detailed remediation plan with steps

3. Return PURE JSON (no markdown, no text outside JSON):
```json
{{
  "remediation_plans": [
    {{
      "violation": <original violation object>,
      "strategy": "llm",
      "batching": "single",
      "priority": 9,
      "action": "split_file",
      "complexity": "high",
      "estimated_effort": "10 min",
      "steps": [
        "Identify cohesive configuration groups",
        "Extract database config to separate file",
        "Extract Redis config to separate file",
        "Update imports in dependent files"
      ],
      "requires_tools": ["editor", "workflow"]
    }}
  ],
  "summary": {{
    "total": {len(violations)},
    "auto_refactorable": <count>,
    "report_only": <count>,
    "lsp_routable": <count>,
    "llm_routable": <count>
  }}
}}
```

**ROUTING RULES:**

**CRITICAL:** Distinguish PUBLIC API changes vs INTERNAL implementation changes

**LSP Actions (PUBLIC API changes - need cross-file dependency analysis):**
- {self.LSP_ACTIONS}
- Use when: Renaming/removing/changing PUBLIC exports
- Requires: LSP to find all external usages

**LLM Actions (INTERNAL refactorings - no external API impact):**
- {self.LLM_ACTIONS}
- Use when: Internal logic changes, preserving public API
- Can: Create private helpers, split files with re-exports, deprecate APIs
- CANNOT: Break external consumers' code

**CRITICAL RULE:** Pure LLM can ONLY change internal implementation.
- ✅ Extract private helper functions
- ✅ Split file and re-export (preserve external API)
- ✅ Create new helper files with new exports (additive)
- ✅ Deprecate old API (keep old + add new)
- ❌ Rename PUBLIC exports without LSP
- ❌ Remove PUBLIC exports without LSP
- ❌ Change PUBLIC function signatures without LSP

**BATCHING RULES:**
- Small file (<300 lines) + few violations (<=5) → batch
- Large file (>=300 lines) OR many violations (>5) → single
- High severity violations → single
- File risk score > 100 → single

**AUTO-REFACTORABLE CRITERIA:**
- Has clear, actionable steps
- No manual design decisions needed
- Low risk of breaking changes
- Can be automated with tools

**REPORT-ONLY CRITERIA:**
- Requires architectural decisions
- Needs human judgment
- Too risky to automate
- Requires extensive testing
"""

        logger.info("▶ Executing AWS Strands Planner Agent...")
        
        # Execute agent (call like a function)
        response = self.agent(full_prompt)
        
        logger.info("✅ Planner complete")
        
        # Extract text from response (handle different response types)
        if hasattr(response, 'content'):
            response_text = response.content
        elif isinstance(response, str):
            response_text = response
        else:
            response_text = str(response)
            
        logger.info(f"Response preview: {response_text[:200]}...")
        
        # Parse JSON (handle markdown code blocks)
        plans_data = self._extract_json(response_text)
        
        if not plans_data:
            logger.error("Failed to extract JSON from planner response")
            return self._create_fallback_plans(violations)
        
        logger.info(f"Generated {len(plans_data.get('remediation_plans', []))} remediation plans")
        
        return plans_data
    
    def _extract_json(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract JSON from response (handles markdown code blocks)."""
        import re
        
        # Try to find JSON in markdown code blocks
        json_pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
        matches = re.findall(json_pattern, text, re.DOTALL)
        
        if matches:
            try:
                return json.loads(matches[0])
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON from code block: {e}")
        
        # Try to parse entire response as JSON
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        
        # Try to find raw JSON object
        try:
            start = text.find('{')
            end = text.rfind('}') + 1
            if start != -1 and end > start:
                return json.loads(text[start:end])
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}")
        
        return None
    
    def _create_fallback_plans(self, violations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create simple fallback plans if LLM fails."""
        plans = []
        
        for violation in violations:
            # Simple heuristic routing
            action = self._infer_action(violation)
            strategy = "lsp" if action in self.LSP_ACTIONS else "llm"
            
            plans.append({
                "violation": violation,
                "strategy": strategy,
                "batching": "single",
                "priority": self._calculate_priority(violation),
                "action": action,
                "complexity": "medium",
                "estimated_effort": "5 min",
                "steps": [f"Apply {action} refactoring"],
                "requires_tools": ["editor", "workflow"]
            })
        
        return {
            "remediation_plans": plans,
            "summary": {
                "total": len(violations),
                "auto_refactorable": len(plans),
                "report_only": 0,
                "lsp_routable": sum(1 for p in plans if p['strategy'] == 'lsp'),
                "llm_routable": sum(1 for p in plans if p['strategy'] == 'llm')
            }
        }
    
    def _infer_action(self, violation: Dict[str, Any]) -> str:
        """Infer action type from violation."""
        rationale = violation.get('rationale', '').lower()
        
        if 'file exceeds' in rationale or 'file too large' in rationale:
            return 'split_file'
        elif 'duplication' in violation.get('category', ''):
            return 'extract_method'
        elif 'nesting' in rationale:
            return 'reduce_nesting'
        elif 'dependency' in rationale:
            return 'inject_dependency'
        else:
            return 'extract_method'
    
    def _calculate_priority(self, violation: Dict[str, Any]) -> int:
        """Calculate priority (1-10) based on severity."""
        severity_map = {
            'high': 9,
            'medium': 6,
            'low': 3
        }
        return severity_map.get(violation.get('severity', 'medium'), 5)
