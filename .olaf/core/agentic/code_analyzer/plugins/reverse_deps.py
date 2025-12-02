"""
Reverse Dependencies Plugin

Finds all files that depend on a target file or package.
Answers the question: "Who will break if I change this?"
"""

from typing import Dict, Any, List, Set
from pathlib import Path
import json
from plugin_system import Plugin, PluginResult, register_plugin


@register_plugin
class ReverseDependencyFinder(Plugin):
    
    @property
    def name(self) -> str:
        return "reverse-deps"
    
    @property
    def description(self) -> str:
        return "Finds all files that depend on target file/package"
    
    def get_required_params(self) -> List[str]:
        return ["target", "dependency_graph_path"]
    
    def get_optional_params(self) -> Dict[str, Any]:
        return {
            "include_transitive": False,  # Include indirect dependencies
            "max_depth": 3,  # How deep to trace transitive deps
            "show_paths": True  # Show dependency paths
        }
    
    def analyze(self, target: str, dependency_graph_path: str,
                include_transitive: bool = False, max_depth: int = 3,
                show_paths: bool = True) -> PluginResult:
        
        try:
            # Load dependency graph
            with open(dependency_graph_path) as f:
                dep_graph = json.load(f)
            
            # Normalize target (could be file or package)
            target = Path(target).as_posix()
            
            # Find direct dependents
            direct_deps = self._find_direct_dependents(target, dep_graph)
            
            # Find transitive dependents if requested
            transitive_deps = set()
            dependency_paths = {}
            
            if include_transitive and direct_deps:
                transitive_deps, dependency_paths = self._find_transitive_dependents(
                    target, dep_graph, max_depth, show_paths
                )
            
            # Calculate coupling metrics
            coupling_score = self._calculate_coupling_score(
                len(direct_deps),
                len(transitive_deps),
                len(dep_graph['files'])
            )
            
            # Categorize by impact
            impact_level = self._assess_impact(coupling_score)
            
            results = {
                "target": target,
                "direct_dependents": sorted(list(direct_deps)),
                "direct_count": len(direct_deps),
                "transitive_dependents": sorted(list(transitive_deps)) if include_transitive else [],
                "transitive_count": len(transitive_deps),
                "total_affected": len(direct_deps) + len(transitive_deps),
                "coupling_score": coupling_score,
                "impact_level": impact_level,
                "dependency_paths": dependency_paths if show_paths else {}
            }
            
            warnings = self._generate_warnings(results)
            
            return PluginResult(
                plugin_name=self.name,
                success=True,
                data=results,
                warnings=warnings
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
    
    def _find_direct_dependents(self, target: str, dep_graph: Dict) -> Set[str]:
        """Find files that directly import/depend on target"""
        direct_deps = set()
        
        # Check if target is a file
        if target in dep_graph['files']:
            # Look for files importing this file's package
            target_path = Path(target)
            target_package = str(target_path.parent).replace('\\', '/')
            
            # Try different package name formats
            package_variants = [
                target_package,
                f"{target_path.parent.name}",  # Just directory name
                str(target_path.with_suffix('')).replace('\\', '/'),  # Without extension
            ]
            
            for variant in package_variants:
                if variant in dep_graph.get('reverse_dependencies', {}):
                    direct_deps.update(dep_graph['reverse_dependencies'][variant])
        
        # Check if target is a package
        elif target in dep_graph.get('reverse_dependencies', {}):
            direct_deps.update(dep_graph['reverse_dependencies'][target])
        
        # Also check files that have target in their internal dependencies
        for file_path, file_data in dep_graph['files'].items():
            internal_deps = file_data.get('internal', [])
            # Check if any internal dep matches the target
            for dep in internal_deps:
                if target in dep or dep in target:
                    direct_deps.add(file_path)
        
        # Remove the target itself from results
        direct_deps.discard(target)
        
        return direct_deps
    
    def _find_transitive_dependents(self, target: str, dep_graph: Dict, 
                                   max_depth: int, track_paths: bool) -> tuple:
        """Find files that indirectly depend on target (dependencies of dependencies)"""
        visited = set()
        transitive = set()
        paths = {}
        
        def traverse(current: str, depth: int, path: List[str]):
            if depth > max_depth or current in visited:
                return
            
            visited.add(current)
            current_deps = self._find_direct_dependents(current, dep_graph)
            
            for dep in current_deps:
                if dep != target and dep not in path:  # Avoid cycles
                    transitive.add(dep)
                    if track_paths:
                        full_path = path + [dep]
                        if dep not in paths or len(full_path) < len(paths[dep]):
                            paths[dep] = full_path
                    traverse(dep, depth + 1, path + [dep])
        
        # Start from direct dependents
        direct = self._find_direct_dependents(target, dep_graph)
        for dep in direct:
            traverse(dep, 1, [target, dep])
        
        # Remove direct deps from transitive (we want only indirect)
        transitive -= direct
        
        return transitive, paths
    
    def _calculate_coupling_score(self, direct_count: int, 
                                  transitive_count: int, 
                                  total_files: int) -> int:
        """Calculate coupling score (0-100)"""
        if total_files == 0:
            return 0
        
        # Direct dependencies weighted more heavily
        direct_ratio = (direct_count / total_files) * 70
        transitive_ratio = (transitive_count / total_files) * 30
        
        score = int(direct_ratio + transitive_ratio)
        return min(100, score)
    
    def _assess_impact(self, coupling_score: int) -> str:
        """Assess impact level based on coupling"""
        if coupling_score < 10:
            return "low"
        elif coupling_score < 30:
            return "medium"
        elif coupling_score < 60:
            return "high"
        else:
            return "critical"
    
    def _generate_warnings(self, results: Dict) -> List[str]:
        """Generate warnings based on dependency analysis"""
        warnings = []
        
        if results['impact_level'] == 'critical':
            warnings.append(
                f"🔴 CRITICAL COUPLING: {results['direct_count']} direct dependents. "
                f"Changes here will break many files!"
            )
        elif results['impact_level'] == 'high':
            warnings.append(
                f"⚠️  HIGH COUPLING: {results['direct_count']} direct dependents. "
                f"Review changes carefully."
            )
        
        if results['transitive_count'] > results['direct_count'] * 2:
            warnings.append(
                f"⚠️  CASCADING IMPACT: {results['transitive_count']} indirect dependents. "
                f"Changes ripple widely through codebase."
            )
        
        if results['coupling_score'] > 70:
            warnings.append(
                f"💡 SUGGESTION: Consider breaking this into smaller, less coupled modules."
            )
        
        return warnings


if __name__ == "__main__":
    # Example usage
    from plugin_system import registry
    
    result = registry.run(
        "reverse-deps",
        target="handlers/accounts.go",
        dependency_graph_path="../dependencies.json",
        include_transitive=True,
        max_depth=2
    )
    
    if result.success:
        print(f"\n✓ Reverse Dependency Analysis")
        print(f"Target: {result.data['target']}")
        print(f"Direct Dependents: {result.data['direct_count']}")
        print(f"Transitive Dependents: {result.data['transitive_count']}")
        print(f"Coupling Score: {result.data['coupling_score']}/100 ({result.data['impact_level']})")
        
        if result.data['direct_dependents']:
            print(f"\nDirect Dependencies:")
            for dep in result.data['direct_dependents'][:10]:
                print(f"  → {dep}")
        
        if result.warnings:
            print(f"\nWarnings:")
            for w in result.warnings:
                print(f"  {w}")
    else:
        print(f"❌ Error: {result.errors}")
