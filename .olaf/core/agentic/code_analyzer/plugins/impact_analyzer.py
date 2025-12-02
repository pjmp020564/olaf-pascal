"""
Impact Analyzer Plugin

Finds files that will be affected by changes to a target file:
- Files that import the target (reverse dependencies)
- Test files related to the target
- Files in the same package
"""

from typing import Dict, Any, List
from pathlib import Path
import json
import re
from plugin_system import Plugin, PluginResult, register_plugin


@register_plugin
class ImpactAnalyzer(Plugin):
    
    @property
    def name(self) -> str:
        return "impact-analyzer"
    
    @property
    def description(self) -> str:
        return "Finds files affected by changes to a target file"
    
    def get_required_params(self) -> List[str]:
        return ["target_file", "dependency_graph_path"]
    
    def get_optional_params(self) -> Dict[str, Any]:
        return {
            "include_tests": True,
            "include_same_package": True,
            "max_depth": 2  # How many levels of dependencies to trace
        }
    
    def analyze(self, target_file: str, dependency_graph_path: str, 
                include_tests: bool = True, include_same_package: bool = True,
                max_depth: int = 2) -> PluginResult:
        
        try:
            # Load dependency graph
            with open(dependency_graph_path) as f:
                dep_graph = json.load(f)
            
            # Normalize target file path
            target = Path(target_file).as_posix()
            if not any(target in f for f in dep_graph['files'].keys()):
                # Try to find it
                matching = [f for f in dep_graph['files'].keys() if f.endswith(target)]
                if matching:
                    target = matching[0]
                else:
                    return PluginResult(
                        plugin_name=self.name,
                        success=False,
                        data={},
                        errors=[f"File not found in dependency graph: {target_file}"]
                    )
            
            affected_files = set()
            
            # 1. Find files that import this file's packages
            file_info = dep_graph['files'].get(target, {})
            internal_packages = file_info.get('internal', [])
            
            for pkg in internal_packages:
                reverse_deps = dep_graph['reverse_dependencies'].get(pkg, [])
                affected_files.update(reverse_deps)
            
            # 2. Find files in same package
            if include_same_package:
                target_dir = str(Path(target).parent)
                same_package = [
                    f for f in dep_graph['files'].keys()
                    if str(Path(f).parent) == target_dir and f != target
                ]
                affected_files.update(same_package)
            
            # 3. Find test files
            test_files = []
            if include_tests:
                test_files = self._find_test_files(target, dep_graph['files'].keys())
            
            # 4. Categorize by impact level
            impact_analysis = {
                "target_file": target,
                "direct_importers": list(affected_files),
                "same_package_files": same_package if include_same_package else [],
                "test_files": test_files,
                "total_affected": len(affected_files) + len(test_files),
                "impact_level": self._assess_impact_level(len(affected_files))
            }
            
            return PluginResult(
                plugin_name=self.name,
                success=True,
                data=impact_analysis,
                warnings=self._generate_warnings(impact_analysis)
            )
            
        except Exception as e:
            return PluginResult(
                plugin_name=self.name,
                success=False,
                data={},
                errors=[f"Analysis failed: {str(e)}"]
            )
    
    def _find_test_files(self, target_file: str, all_files: List[str]) -> List[str]:
        """Find test files related to target"""
        test_files = []
        
        # Extract base name (e.g., accounts.go -> accounts)
        base_name = Path(target_file).stem
        target_dir = Path(target_file).parent
        
        # Common test patterns
        patterns = [
            f"{base_name}_test",      # accounts_test.go
            f"test_{base_name}",      # test_accounts.py
            f"{base_name}.test",      # accounts.test.js
            f"{base_name}.spec",      # accounts.spec.js
        ]
        
        for f in all_files:
            f_lower = f.lower()
            # Check if it's in tests directory
            if 'test' in f_lower or 'spec' in f_lower:
                # Check if it matches the target name
                for pattern in patterns:
                    if pattern.lower() in f_lower:
                        test_files.append(f)
                        break
        
        return test_files
    
    def _assess_impact_level(self, num_affected: int) -> str:
        """Assess the impact level based on number of affected files"""
        if num_affected == 0:
            return "low"
        elif num_affected < 5:
            return "medium"
        elif num_affected < 20:
            return "high"
        else:
            return "critical"
    
    def _generate_warnings(self, analysis: Dict) -> List[str]:
        """Generate warnings based on impact analysis"""
        warnings = []
        
        if analysis['impact_level'] == 'critical':
            warnings.append(
                f"⚠️  CRITICAL: {analysis['total_affected']} files affected. "
                "Consider breaking this into smaller changes."
            )
        elif analysis['impact_level'] == 'high':
            warnings.append(
                f"⚠️  HIGH IMPACT: {analysis['total_affected']} files affected. "
                "Review all changes carefully."
            )
        
        if not analysis['test_files']:
            warnings.append(
                "⚠️  No test files found. Consider adding tests."
            )
        
        return warnings


if __name__ == "__main__":
    # Example usage
    from plugin_system import registry
    
    result = registry.run(
        "impact-analyzer",
        target_file="handlers/accounts.go",
        dependency_graph_path="dependencies.json"
    )
    
    print(f"\n✓ Analysis complete")
    print(f"Impact Level: {result.data['impact_level']}")
    print(f"Total Affected: {result.data['total_affected']}")
    print(f"\nDirect Importers ({len(result.data['direct_importers'])}):")
    for f in result.data['direct_importers'][:10]:
        print(f"  → {f}")
    
    if result.warnings:
        print(f"\nWarnings:")
        for w in result.warnings:
            print(f"  {w}")
