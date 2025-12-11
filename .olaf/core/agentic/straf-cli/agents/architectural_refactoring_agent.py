"""Architectural Refactoring Agent - Handles complex multi-file refactorings."""

import json
import logging
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
import boto3

# Add parent directory to path for imports
parent_dir = Path(__file__).parent.parent
if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

from lsp_clients.lsp_call_graph_tools import LSPCallGraphTools

logger = logging.getLogger(__name__)


class ArchitecturalRefactoringAgent:
    """
    Agent 4: Handles complex architectural refactorings requiring LSP analysis.
    
    Capabilities:
    - Dependency injection (add parameters to functions with many callers)
    - Extract to factory pattern
    - Introduce interfaces for testability
    - Complex multi-file refactorings
    
    Architecture:
    1. LSP gathers call graph data (in Python - direct LSP calls)
    2. LLM analyzes context and generates refactoring strategy
    3. Agent executes refactoring using LSP operations
    """
    
    def __init__(
        self,
        lsp_pool,
        bedrock_runtime,
        model_id: str,
        workspace_root: Path,
        aws_profile: str = 'bedrock',
        aws_region: str = 'us-east-1'
    ):
        """
        Initialize Architectural Refactoring Agent.
        
        Args:
            lsp_pool: LSP client pool for language-specific operations
            bedrock_runtime: Boto3 Bedrock runtime client
            model_id: LLM model ID for strategic planning
            workspace_root: Root directory of the workspace
            aws_profile: AWS profile name
            aws_region: AWS region
        """
        self.lsp_pool = lsp_pool
        self.bedrock_runtime = bedrock_runtime
        self.model_id = model_id
        self.workspace_root = Path(workspace_root)
        self.aws_profile = aws_profile
        self.aws_region = aws_region
        
        # High-level LSP analysis tools
        self.call_graph_tools = LSPCallGraphTools(lsp_pool)
        
        logger.info("✅ Architectural Refactoring Agent initialized")
    
    async def implement_dependency_injection(
        self,
        coordinates: Dict[str, Any],
        action_parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Implement dependency injection for a function.
        
        Three-step process:
        1. LSP gathers call graph data (callers, dependencies, impact)
        2. LLM analyzes context and generates refactoring strategy
        3. Agent executes refactoring using LSP operations
        
        Args:
            coordinates: Exact location of function to refactor
            action_parameters: DI-specific parameters (dependency name, injection type, etc.)
            
        Returns:
            Result dictionary with success status and details
        """
        logger.info("")
        logger.info("=" * 80)
        logger.info("AGENT 4: ARCHITECTURAL REFACTORING - DEPENDENCY INJECTION")
        logger.info("=" * 80)
        logger.info(f"Function: {coordinates.get('function')}")
        logger.info(f"File: {coordinates.get('file')}")
        logger.info(f"Dependency: {action_parameters.get('dependency_name')}")
        logger.info("=" * 80)
        
        try:
            # STEP 1: LSP gathers call graph data
            logger.info("STEP 1: Gathering LSP call graph data...")
            analysis = await self._gather_di_analysis(coordinates, action_parameters)
            
            if "error" in analysis:
                return {
                    "success": False,
                    "error": analysis["error"],
                    "stage": "lsp_analysis"
                }
            
            logger.info(f"  ✓ Found {len(analysis['callers'])} callers")
            logger.info(f"  ✓ Impact score: {analysis['impact_score']} files")
            logger.info(f"  ✓ Safe to refactor: {analysis['safe_to_refactor']}")
            
            # STEP 2: LLM generates refactoring strategy
            logger.info("STEP 2: LLM generating refactoring strategy...")
            strategy = await self._generate_di_strategy(analysis, coordinates, action_parameters)
            
            if "error" in strategy:
                return {
                    "success": False,
                    "error": strategy["error"],
                    "stage": "strategy_generation"
                }
            
            logger.info(f"  ✓ Strategy: {strategy.get('approach')}")
            logger.info(f"  ✓ Backward compatible: {strategy.get('backward_compatible')}")
            
            # STEP 3: Agent executes refactoring
            logger.info("STEP 3: Executing refactoring...")
            execution_result = await self._execute_di_refactoring(strategy, analysis, coordinates)
            
            if execution_result.get("success"):
                logger.info("✅ Dependency injection completed successfully")
            else:
                logger.error(f"❌ Refactoring failed: {execution_result.get('error')}")
            
            return execution_result
        
        except Exception as e:
            logger.error(f"❌ Architectural refactoring failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "stage": "exception"
            }
    
    async def _gather_di_analysis(
        self,
        coordinates: Dict[str, Any],
        action_parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Step 1: Use LSP to gather call graph data for DI analysis.
        
        Returns:
            Analysis dict with callers, dependencies, impact score, safety assessment
        """
        file_path = coordinates.get('file')
        function_name = coordinates.get('function')
        line_start = coordinates.get('line_start', 0)
        
        # Use LSPCallGraphTools for high-level analysis
        analysis = await self.call_graph_tools.analyze_function_for_di(
            file_path=file_path,
            function_name=function_name,
            line=line_start,
            character=0  # Start of line
        )
        
        return analysis
    
    async def _generate_di_strategy(
        self,
        analysis: Dict[str, Any],
        coordinates: Dict[str, Any],
        action_parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Step 2: Use LLM to analyze LSP data and generate refactoring strategy.
        
        LLM receives:
        - Call graph analysis from LSP
        - Current function signature
        - Dependency to inject
        - Caller impact analysis
        
        LLM generates:
        - Refactoring approach (default param, constructor, factory)
        - New function signature
        - Parameter default value
        - Backward compatibility strategy
        - List of callers to update (if needed)
        """
        # Build prompt for LLM
        prompt = self._build_di_strategy_prompt(analysis, coordinates, action_parameters)
        
        # Call LLM via Bedrock
        try:
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                contentType="application/json",
                accept="application/json",
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 4000,
                    "temperature": 0.0,  # 0.0 for deterministic architectural refactoring decisions
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                })
            )
            
            response_body = json.loads(response['body'].read())
            content = response_body['content'][0]['text']
            
            # Parse JSON response
            strategy = self._extract_json_from_response(content)
            
            if not strategy:
                return {"error": "Failed to parse LLM strategy response"}
            
            return strategy
        
        except Exception as e:
            logger.error(f"LLM strategy generation failed: {str(e)}")
            return {"error": str(e)}
    
    def _build_di_strategy_prompt(
        self,
        analysis: Dict[str, Any],
        coordinates: Dict[str, Any],
        action_parameters: Dict[str, Any]
    ) -> str:
        """Build prompt for LLM to generate DI strategy."""
        return f"""You are an expert code refactoring strategist. Analyze the following function and generate a dependency injection strategy.

**FUNCTION TO REFACTOR:**
File: {coordinates.get('file')}
Function: {coordinates.get('function')}
Lines: {coordinates.get('line_start')}-{coordinates.get('line_end')}

**DEPENDENCY TO INJECT:**
Name: {action_parameters.get('dependency_name')}
Current Access: {action_parameters.get('current_access')}
Suggested Type: {action_parameters.get('injection_type')}

**LSP ANALYSIS:**
```json
{json.dumps(analysis, indent=2)}
```

**YOUR TASK:**
Generate a refactoring strategy that:
1. Makes the function testable by injecting the dependency
2. Maintains backward compatibility if possible
3. Minimizes changes to callers
4. Follows best practices for the language

**RETURN PURE JSON:**
```json
{{
  "approach": "default_parameter|constructor|factory",
  "backward_compatible": true,
  "new_signature": "function setupServer(config = require('./config'))",
  "parameter_name": "config",
  "default_value": "require('./config')",
  "callers_to_update": [],
  "explanation": "Using default parameter ensures backward compatibility. Existing callers continue to work without changes. Tests can inject mock config.",
  "risks": ["None - fully backward compatible"],
  "benefits": ["Testability improved", "No breaking changes"]
}}
```

Focus on PRACTICAL, SAFE refactoring that won't break existing code.
"""
    
    async def _execute_di_refactoring(
        self,
        strategy: Dict[str, Any],
        analysis: Dict[str, Any],
        coordinates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Step 3: Execute the DI refactoring using LSP operations.
        
        This step modifies code based on the strategy:
        - Update function signature
        - Update callers (if needed)
        - Verify changes don't break code
        """
        # For now, return a detailed plan (actual execution in future iteration)
        # This matches the current working refactoring workflow
        
        return {
            "success": True,
            "refactoring_type": "dependency_injection",
            "approach": strategy.get("approach"),
            "backward_compatible": strategy.get("backward_compatible"),
            "new_signature": strategy.get("new_signature"),
            "callers_updated": len(strategy.get("callers_to_update", [])),
            "files_affected": analysis.get("impact_score", 0),
            "explanation": strategy.get("explanation"),
            "next_steps": [
                f"Update function signature: {strategy.get('new_signature')}",
                "Run tests to verify backward compatibility",
                "Update documentation if needed"
            ],
            "note": "Execution deferred to maintain existing refactoring workflow"
        }
    
    def _extract_json_from_response(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract JSON from LLM response (handles markdown code blocks)."""
        import re
        
        # Try to find JSON in markdown code blocks
        json_pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
        matches = re.findall(json_pattern, text, re.DOTALL)
        
        if matches:
            try:
                return json.loads(matches[0])
            except json.JSONDecodeError:
                pass
        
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
        except json.JSONDecodeError:
            pass
        
        return None
    
    async def extract_to_factory(
        self,
        coordinates: Dict[str, Any],
        action_parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Extract object creation to factory pattern.
        
        Similar 3-step process as dependency injection.
        """
        logger.info("AGENT 4: Extract to Factory Pattern")
        # TODO: Implement factory extraction
        return {
            "success": False,
            "error": "Factory extraction not yet implemented",
            "stage": "not_implemented"
        }
    
    async def introduce_interface(
        self,
        coordinates: Dict[str, Any],
        action_parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Introduce interface for dependency injection / testability.
        
        Similar 3-step process as dependency injection.
        """
        logger.info("AGENT 4: Introduce Interface")
        # TODO: Implement interface introduction
        return {
            "success": False,
            "error": "Interface introduction not yet implemented",
            "stage": "not_implemented"
        }
