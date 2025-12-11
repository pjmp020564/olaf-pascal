"""High-level LSP call graph analysis tools for architectural refactoring."""

from pathlib import Path
from typing import Dict, List, Any, Optional
import re


class LSPCallGraphTools:
    """High-level analysis methods that orchestrate LSP queries for architectural insights."""
    
    def __init__(self, lsp_pool):
        """Initialize with LSP client pool."""
        self.lsp_pool = lsp_pool
    
    async def analyze_function_for_di(
        self,
        file_path: str,
        function_name: str,
        line: int,
        character: int
    ) -> Dict[str, Any]:
        """
        Analyze a function to determine if it's a good candidate for dependency injection.
        
        Args:
            file_path: Path to the file containing the function
            function_name: Name of the function to analyze
            line: Line number of the function declaration
            character: Character position in the line
            
        Returns:
            Dictionary containing:
            - function_location: Location details (file, line, character)
            - current_dependencies: List of dependencies (imports/requires)
            - callers: List of locations that call this function
            - impact_score: Number of files affected by refactoring
            - safe_to_refactor: Whether backward-compatible DI is possible
            - suggested_injection: Recommended injection approach
        """
        path_obj = Path(file_path)
        
        # Get the appropriate LSP client
        client = await self.lsp_pool.get_client_for_file(path_obj)
        if not client:
            return {
                "error": f"No LSP client available for {file_path}",
                "safe_to_refactor": False
            }
        
        # Gather LSP data
        try:
            # Get incoming calls (who calls this function)
            incoming_calls = await client.get_call_hierarchy_incoming(path_obj, line, character)
            
            # Get outgoing calls (what this function calls/requires)
            outgoing_calls = await client.get_call_hierarchy_outgoing(path_obj, line, character)
            
            # Get references to understand usage patterns
            references = await client.get_references(path_obj, line, character)
            
            # Get symbols in the file to understand dependencies
            symbols = await client.get_symbols(path_obj)
            
        except Exception as e:
            return {
                "error": f"LSP query failed: {str(e)}",
                "safe_to_refactor": False
            }
        
        # Analyze dependencies
        current_dependencies = self._extract_dependencies(outgoing_calls, symbols)
        
        # Analyze callers
        callers = self._extract_caller_info(incoming_calls, references)
        
        # Calculate impact score
        affected_files = set()
        for caller in callers:
            if 'uri' in caller:
                affected_files.add(caller['uri'])
        impact_score = len(affected_files)
        
        # Determine if safe to refactor (can use default parameters for backward compatibility)
        safe_to_refactor = self._is_safe_for_di(current_dependencies, callers)
        
        # Suggest injection approach
        suggested_injection = self._suggest_injection_approach(
            current_dependencies,
            len(callers),
            safe_to_refactor
        )
        
        return {
            "function_location": {
                "file": str(file_path),
                "function_name": function_name,
                "line": line,
                "character": character
            },
            "current_dependencies": current_dependencies,
            "callers": callers,
            "impact_score": impact_score,
            "safe_to_refactor": safe_to_refactor,
            "suggested_injection": suggested_injection
        }
    
    def _extract_dependencies(self, outgoing_calls: List[Dict], symbols: List[Dict]) -> List[Dict]:
        """Extract dependency information from outgoing calls and symbols."""
        dependencies = []
        
        # Look for require(), import, etc. in outgoing calls
        for call in outgoing_calls:
            if 'to' in call:
                target = call['to']
                # Check if it looks like a dependency (require, import, etc.)
                if any(keyword in str(target).lower() for keyword in ['require', 'import', 'config']):
                    dependencies.append({
                        "type": "call",
                        "target": target,
                        "location": call.get('from', {})
                    })
        
        # Look for import/require statements in symbols
        for symbol in symbols:
            symbol_name = symbol.get('name', '')
            if any(keyword in symbol_name.lower() for keyword in ['require', 'import']):
                dependencies.append({
                    "type": "import",
                    "name": symbol_name,
                    "location": symbol.get('location', {})
                })
        
        return dependencies
    
    def _extract_caller_info(self, incoming_calls: List[Dict], references: List[Dict]) -> List[Dict]:
        """Extract caller information from incoming calls and references."""
        callers = []
        
        # Process incoming calls
        for call in incoming_calls:
            if 'from' in call:
                caller = call['from']
                callers.append({
                    "type": "call",
                    "location": caller.get('range', {}),
                    "uri": caller.get('uri', ''),
                    "name": caller.get('name', 'unknown')
                })
        
        # Process references (may include more than just calls)
        for ref in references:
            callers.append({
                "type": "reference",
                "location": ref.get('range', {}),
                "uri": ref.get('uri', ''),
                "name": "reference"
            })
        
        return callers
    
    def _is_safe_for_di(self, dependencies: List[Dict], callers: List[Dict]) -> bool:
        """
        Determine if it's safe to inject dependencies using default parameters.
        
        Safe if:
        - Dependencies are statically resolvable (not dynamic)
        - Number of callers is manageable
        - No circular dependencies detected
        """
        # Check for dynamic dependencies (less safe)
        has_dynamic_deps = any(
            'dynamic' in str(dep).lower() or 'runtime' in str(dep).lower()
            for dep in dependencies
        )
        
        if has_dynamic_deps:
            return False
        
        # If too many callers, might be risky
        if len(callers) > 100:
            return False
        
        return True
    
    def _suggest_injection_approach(
        self,
        dependencies: List[Dict],
        caller_count: int,
        is_safe: bool
    ) -> Dict[str, Any]:
        """Suggest the best dependency injection approach."""
        
        if not is_safe:
            return {
                "approach": "manual_refactor",
                "reason": "Complex dependencies or too many callers",
                "recommendation": "Consider factory pattern or incremental migration"
            }
        
        if caller_count == 0:
            return {
                "approach": "constructor_injection",
                "reason": "No existing callers, clean slate",
                "recommendation": "Use constructor/parameter injection"
            }
        
        if caller_count < 10:
            return {
                "approach": "parameter_injection_with_updates",
                "reason": "Few callers, can update them all",
                "recommendation": "Add parameter to function, update all callers"
            }
        
        # Default: backward compatible approach
        return {
            "approach": "default_parameter",
            "reason": "Many callers exist, need backward compatibility",
            "recommendation": "Add optional parameter with default value (current behavior)",
            "example": "function(config = require('./config'))"
        }
    
    async def find_all_usages(
        self,
        file_path: str,
        symbol_name: str,
        line: int,
        character: int
    ) -> Dict[str, Any]:
        """
        Find all usages of a symbol across the codebase.
        
        Returns:
            - total_references: Count of all references
            - files_affected: List of unique files
            - reference_details: Detailed list of each reference location
        """
        path_obj = Path(file_path)
        client = await self.lsp_pool.get_client_for_file(path_obj)
        
        if not client:
            return {"error": "No LSP client available"}
        
        try:
            references = await client.get_references(path_obj, line, character)
            
            files_affected = set()
            reference_details = []
            
            for ref in references:
                uri = ref.get('uri', '')
                files_affected.add(uri)
                reference_details.append({
                    "file": uri,
                    "range": ref.get('range', {}),
                    "context": ref.get('context', {})
                })
            
            return {
                "total_references": len(references),
                "files_affected": list(files_affected),
                "reference_details": reference_details
            }
        
        except Exception as e:
            return {"error": f"Failed to find usages: {str(e)}"}
    
    async def analyze_architectural_impact(
        self,
        file_path: str,
        refactoring_type: str,
        target_elements: List[Dict]
    ) -> Dict[str, Any]:
        """
        Analyze the architectural impact of a proposed refactoring.
        
        Args:
            file_path: File being refactored
            refactoring_type: Type of refactoring (e.g., "dependency_injection", "extract_interface")
            target_elements: List of code elements being refactored
            
        Returns:
            Impact analysis including affected files, risk level, and recommendations
        """
        total_affected_files = set()
        total_references = 0
        element_impacts = []
        
        for element in target_elements:
            analysis = await self.analyze_function_for_di(
                file_path,
                element.get('name', ''),
                element.get('line', 0),
                element.get('character', 0)
            )
            
            element_impacts.append(analysis)
            total_references += len(analysis.get('callers', []))
            total_affected_files.update(
                caller.get('uri', '') for caller in analysis.get('callers', [])
            )
        
        # Determine risk level
        risk_level = self._calculate_risk_level(len(total_affected_files), total_references)
        
        return {
            "refactoring_type": refactoring_type,
            "total_affected_files": len(total_affected_files),
            "total_references": total_references,
            "affected_files": list(total_affected_files),
            "element_impacts": element_impacts,
            "risk_level": risk_level,
            "recommendation": self._get_risk_recommendation(risk_level)
        }
    
    def _calculate_risk_level(self, file_count: int, reference_count: int) -> str:
        """Calculate risk level based on impact metrics."""
        if file_count > 50 or reference_count > 200:
            return "high"
        elif file_count > 20 or reference_count > 50:
            return "medium"
        else:
            return "low"
    
    def _get_risk_recommendation(self, risk_level: str) -> str:
        """Get recommendation based on risk level."""
        recommendations = {
            "low": "Safe to proceed with automated refactoring",
            "medium": "Recommend incremental refactoring with comprehensive testing",
            "high": "High risk - consider manual refactoring or staged approach"
        }
        return recommendations.get(risk_level, "Unknown risk level")
