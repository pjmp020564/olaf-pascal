"""
Dependency Explainer Plugin

Educational tool that explains dependency relationships with examples.
Useful for onboarding new developers and understanding codebase structure.
"""

from typing import Dict, Any, List
from pathlib import Path
import json
from plugin_system import Plugin, PluginResult, register_plugin


@register_plugin
class DependencyExplainer(Plugin):
    
    @property
    def name(self) -> str:
        return "explain-deps"
    
    @property
    def description(self) -> str:
        return "Explains dependency relationships with context and examples"
    
    def get_required_params(self) -> List[str]:
        return ["target_file", "dependency_graph_path"]
    
    def get_optional_params(self) -> Dict[str, Any]:
        return {
            "explain_purpose": True,  # Explain why each dependency exists
            "assess_risk": True,  # Assess risk of each dependency
            "show_alternatives": False  # Suggest alternative approaches
        }
    
    def analyze(self, target_file: str, dependency_graph_path: str,
                explain_purpose: bool = True, assess_risk: bool = True,
                show_alternatives: bool = False) -> PluginResult:
        
        try:
            # Load dependency graph
            with open(dependency_graph_path) as f:
                dep_graph = json.load(f)
            
            # Normalize target file
            target_file = Path(target_file).as_posix()
            
            # Find file in graph
            file_data = None
            for file_path, data in dep_graph['files'].items():
                if target_file in file_path or file_path in target_file:
                    file_data = data
                    target_file = file_path
                    break
            
            if not file_data:
                return PluginResult(
                    plugin_name=self.name,
                    success=False,
                    data={},
                    errors=[f"File not found in dependency graph: {target_file}"]
                )
            
            # Explain internal dependencies
            internal_explanations = []
            for dep in file_data.get('internal', []):
                explanation = self._explain_internal_dependency(
                    target_file, dep, dep_graph, explain_purpose, assess_risk
                )
                internal_explanations.append(explanation)
            
            # Explain external dependencies
            external_explanations = []
            for dep in file_data.get('external', []):
                explanation = self._explain_external_dependency(
                    dep, explain_purpose, assess_risk
                )
                external_explanations.append(explanation)
            
            # Generate overall assessment
            assessment = self._generate_assessment(
                len(file_data.get('internal', [])),
                len(file_data.get('external', [])),
                internal_explanations,
                external_explanations
            )
            
            # Generate alternatives if requested
            alternatives = []
            if show_alternatives:
                alternatives = self._suggest_alternatives(
                    internal_explanations, external_explanations
                )
            
            results = {
                "file": target_file,
                "internal_dependencies": internal_explanations,
                "internal_count": len(internal_explanations),
                "external_dependencies": external_explanations,
                "external_count": len(external_explanations),
                "total_dependencies": len(internal_explanations) + len(external_explanations),
                "assessment": assessment,
                "alternatives": alternatives
            }
            
            return PluginResult(
                plugin_name=self.name,
                success=True,
                data=results
            )
            
        except FileNotFoundError:
            return PluginResult(
                plugin_name=self.name,
                success=False,
                data={},
                errors=[f"Dependency graph not found: {dependency_graph_path}"]
            )
        except Exception as e:
            return PluginResult(
                plugin_name=self.name,
                success=False,
                data={},
                errors=[f"Analysis failed: {str(e)}"]
            )
    
    def _explain_internal_dependency(self, target: str, dependency: str,
                                    dep_graph: Dict, explain_purpose: bool,
                                    assess_risk: bool) -> Dict:
        """Explain an internal (project) dependency"""
        explanation = {
            "dependency": dependency,
            "type": "internal",
            "category": self._categorize_internal_dependency(dependency)
        }
        
        if explain_purpose:
            explanation["purpose"] = self._guess_purpose(target, dependency)
        
        if assess_risk:
            # Find how many files use this dependency
            usage_count = len(dep_graph.get('reverse_dependencies', {}).get(dependency, []))
            explanation["risk_assessment"] = self._assess_internal_risk(
                dependency, usage_count
            )
            explanation["usage_count"] = usage_count
        
        return explanation
    
    def _explain_external_dependency(self, dependency: str, 
                                    explain_purpose: bool,
                                    assess_risk: bool) -> Dict:
        """Explain an external (library/stdlib) dependency"""
        explanation = {
            "dependency": dependency,
            "type": "external",
            "category": self._categorize_external_dependency(dependency)
        }
        
        if explain_purpose:
            explanation["purpose"] = self._guess_external_purpose(dependency)
        
        if assess_risk:
            explanation["risk_assessment"] = self._assess_external_risk(dependency)
        
        return explanation
    
    def _categorize_internal_dependency(self, dep: str) -> str:
        """Categorize internal dependency by type"""
        dep_lower = dep.lower()
        
        if 'model' in dep_lower or 'entity' in dep_lower:
            return "Data Model"
        elif 'db' in dep_lower or 'database' in dep_lower or 'repo' in dep_lower:
            return "Data Access"
        elif 'handler' in dep_lower or 'controller' in dep_lower or 'route' in dep_lower:
            return "Request Handler"
        elif 'service' in dep_lower or 'logic' in dep_lower:
            return "Business Logic"
        elif 'util' in dep_lower or 'helper' in dep_lower:
            return "Utility"
        elif 'config' in dep_lower or 'setting' in dep_lower:
            return "Configuration"
        elif 'type' in dep_lower or 'interface' in dep_lower:
            return "Type Definition"
        else:
            return "Core Module"
    
    def _categorize_external_dependency(self, dep: str) -> str:
        """Categorize external dependency by source"""
        if dep.startswith('github.com/') or dep.startswith('gitlab.com/'):
            return "Third-Party Library"
        elif '/' not in dep and '.' not in dep:
            # Likely standard library
            return "Standard Library"
        elif dep.startswith('encoding/') or dep.startswith('net/') or dep.startswith('os'):
            return "Standard Library"
        else:
            return "External Package"
    
    def _guess_purpose(self, target: str, dependency: str) -> str:
        """Guess why target depends on dependency"""
        dep_lower = dependency.lower()
        target_lower = target.lower()
        
        if 'model' in dep_lower:
            return "Accesses data structures and domain models"
        elif 'db' in dep_lower:
            if 'handler' in target_lower:
                return "Performs database operations for HTTP requests"
            else:
                return "Interacts with database layer"
        elif 'type' in dep_lower:
            return "Uses shared type definitions for consistency"
        elif 'config' in dep_lower:
            return "Reads configuration settings"
        elif 'util' in dep_lower or 'helper' in dep_lower:
            return "Uses utility functions for common operations"
        else:
            return "Integrates with core functionality"
    
    def _guess_external_purpose(self, dependency: str) -> str:
        """Guess purpose of external dependency"""
        dep_lower = dependency.lower()
        
        # Common patterns
        purposes = {
            'json': "JSON encoding/decoding",
            'http': "HTTP server/client operations",
            'sql': "Database interactions",
            'log': "Logging and debugging",
            'fmt': "String formatting and I/O",
            'os': "Operating system interactions",
            'io': "Input/output operations",
            'time': "Time and date operations",
            'strings': "String manipulation",
            'path': "File path operations",
            'context': "Request context management",
            'sync': "Concurrency and synchronization",
            'errors': "Error handling",
            'bufio': "Buffered I/O",
            'crypto': "Cryptographic operations",
            'testing': "Unit testing",
            'mux': "HTTP routing",
            'uuid': "Unique ID generation",
            'jwt': "Authentication tokens",
        }
        
        for keyword, purpose in purposes.items():
            if keyword in dep_lower:
                return purpose
        
        return "External functionality"
    
    def _assess_internal_risk(self, dependency: str, usage_count: int) -> str:
        """Assess risk of internal dependency"""
        if usage_count > 30:
            return f"Low Risk - Stable API (used by {usage_count} files)"
        elif usage_count > 10:
            return f"Medium Risk - Moderate usage (used by {usage_count} files)"
        elif usage_count > 0:
            return f"Medium Risk - Changes may affect {usage_count} files"
        else:
            return "Low Risk - Isolated module"
    
    def _assess_external_risk(self, dependency: str) -> str:
        """Assess risk of external dependency"""
        dep_lower = dependency.lower()
        
        # Standard library = very low risk
        if '/' not in dependency or dependency.startswith('encoding/') or dependency.startswith('net/'):
            if dependency in ['fmt', 'os', 'io', 'time', 'strings', 'log', 'errors']:
                return "Very Low Risk - Go standard library (stable)"
            return "Low Risk - Standard library"
        
        # Well-known libraries
        well_known = ['github.com/gorilla/mux', 'github.com/google/uuid', 
                     'github.com/lib/pq', 'github.com/stretchr/testify']
        if any(lib in dependency for lib in well_known):
            return "Low Risk - Mature, widely-used library"
        
        # GitHub packages
        if 'github.com/' in dependency:
            return "Medium Risk - Third-party dependency (check maintenance status)"
        
        return "Unknown Risk - Verify library quality and maintenance"
    
    def _generate_assessment(self, internal_count: int, external_count: int,
                           internal_deps: List, external_deps: List) -> Dict:
        """Generate overall dependency assessment"""
        total = internal_count + external_count
        
        # Assess dependency health
        if total == 0:
            health = "Excellent"
            comment = "No dependencies - completely isolated"
        elif total < 5:
            health = "Good"
            comment = "Minimal dependencies - easy to maintain"
        elif total < 15:
            health = "Moderate"
            comment = "Reasonable number of dependencies"
        elif total < 30:
            health = "Fair"
            comment = "Many dependencies - review if all are necessary"
        else:
            health = "Poor"
            comment = "Excessive dependencies - consider refactoring"
        
        # Assess balance
        if internal_count > external_count * 3:
            balance = "Internal-heavy - tightly coupled to project"
        elif external_count > internal_count * 3:
            balance = "External-heavy - relies heavily on libraries"
        else:
            balance = "Balanced - good mix of internal and external"
        
        return {
            "health": health,
            "comment": comment,
            "balance": balance,
            "total_dependencies": total,
            "internal_ratio": round(internal_count / total * 100, 1) if total > 0 else 0,
            "external_ratio": round(external_count / total * 100, 1) if total > 0 else 0
        }
    
    def _suggest_alternatives(self, internal_deps: List, external_deps: List) -> List[Dict]:
        """Suggest alternative approaches to reduce dependencies"""
        suggestions = []
        
        # Too many internal dependencies
        if len(internal_deps) > 10:
            suggestions.append({
                "issue": "Many internal dependencies",
                "alternative": "Consider using dependency injection or a facade pattern",
                "benefit": "Reduces coupling and improves testability"
            })
        
        # Check for redundant external deps
        json_libs = [d for d in external_deps if 'json' in d['dependency'].lower()]
        if len(json_libs) > 1:
            suggestions.append({
                "issue": "Multiple JSON libraries detected",
                "alternative": "Standardize on one JSON library",
                "benefit": "Reduces bundle size and API confusion"
            })
        
        return suggestions


if __name__ == "__main__":
    # Example usage
    from plugin_system import registry
    
    result = registry.run(
        "explain-deps",
        target_file="handlers/accounts.go",
        dependency_graph_path="../dependencies.json",
        explain_purpose=True,
        assess_risk=True
    )
    
    if result.success:
        data = result.data
        print(f"\n✓ Dependency Explanation: {data['file']}")
        print(f"\nTotal Dependencies: {data['total_dependencies']}")
        
        print(f"\n📦 INTERNAL Dependencies ({data['internal_count']}):")
        for dep in data['internal_dependencies'][:5]:
            print(f"\n  ✓ {dep['dependency']}")
            print(f"    Category: {dep['category']}")
            if 'purpose' in dep:
                print(f"    Purpose: {dep['purpose']}")
            if 'risk_assessment' in dep:
                print(f"    Risk: {dep['risk_assessment']}")
        
        print(f"\n⚡ EXTERNAL Dependencies ({data['external_count']}):")
        for dep in data['external_dependencies'][:5]:
            print(f"\n  → {dep['dependency']}")
            print(f"    Category: {dep['category']}")
            if 'purpose' in dep:
                print(f"    Purpose: {dep['purpose']}")
            if 'risk_assessment' in dep:
                print(f"    Risk: {dep['risk_assessment']}")
        
        print(f"\n📊 Overall Assessment:")
        for key, value in data['assessment'].items():
            print(f"  {key}: {value}")
    else:
        print(f"❌ Error: {result.errors}")
