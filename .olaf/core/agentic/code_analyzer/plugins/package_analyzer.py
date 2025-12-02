"""
Package Analyzer Plugin

Analyzes package-level dependencies and coupling.
Useful for architecture decisions and API design.
"""

from typing import Dict, Any, List, Set
from pathlib import Path
import json
from collections import defaultdict
from plugin_system import Plugin, PluginResult, register_plugin


@register_plugin
class PackageAnalyzer(Plugin):
    
    @property
    def name(self) -> str:
        return "package-analyzer"
    
    @property
    def description(self) -> str:
        return "Analyzes package-level dependencies and coupling"
    
    def get_required_params(self) -> List[str]:
        return ["package_name", "dependency_graph_path"]
    
    def get_optional_params(self) -> Dict[str, Any]:
        return {
            "show_files": True,  # Show files in package
            "rank_packages": True,  # Rank by coupling
            "suggest_refactoring": True  # Provide suggestions
        }
    
    def analyze(self, package_name: str, dependency_graph_path: str,
                show_files: bool = True, rank_packages: bool = True,
                suggest_refactoring: bool = True) -> PluginResult:
        
        try:
            # Load dependency graph
            with open(dependency_graph_path) as f:
                dep_graph = json.load(f)
            
            # Normalize package name
            package_name = package_name.replace('\\', '/')
            
            # Analyze the package
            package_info = self._analyze_package(package_name, dep_graph)
            
            if not package_info:
                return PluginResult(
                    plugin_name=self.name,
                    success=False,
                    data={},
                    errors=[f"Package not found: {package_name}"]
                )
            
            # Calculate metrics
            metrics = self._calculate_metrics(package_info, dep_graph)
            
            # Generate suggestions if requested
            suggestions = []
            if suggest_refactoring:
                suggestions = self._generate_suggestions(package_info, metrics)
            
            # Rank packages if requested
            package_rankings = []
            if rank_packages:
                package_rankings = self._rank_all_packages(dep_graph)
            
            results = {
                "package": package_name,
                "files_in_package": package_info['files'] if show_files else [],
                "file_count": len(package_info['files']),
                "dependents": package_info['dependents'],
                "dependents_count": len(package_info['dependents']),
                "dependencies": package_info['dependencies'],
                "dependencies_count": len(package_info['dependencies']),
                "metrics": metrics,
                "suggestions": suggestions,
                "package_rankings": package_rankings if rank_packages else []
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
    
    def _analyze_package(self, package_name: str, dep_graph: Dict) -> Dict:
        """Analyze a specific package"""
        # Find all files in this package
        package_files = []
        internal_deps = set()  # File paths this package depends on
        external_deps = set()  # External packages this package uses
        
        for file_path, file_data in dep_graph['files'].items():
            file_package = str(Path(file_path).parent).replace('\\', '/')
            
            # Check if file belongs to this package
            if package_name in file_package or file_package in package_name:
                package_files.append(file_path)
                # Collect internal file dependencies
                internal_deps.update(file_data.get('internal', []))
                # Collect external package dependencies
                external_deps.update(file_data.get('external', []))
        
        if not package_files:
            return None
        
        # Convert internal file deps to package names
        internal_packages = set()
        for dep_file in internal_deps:
            dep_package = str(Path(dep_file).parent).replace('\\', '/')
            # Don't count dependencies within same package
            if dep_package and dep_package != package_name:
                internal_packages.add(dep_package)
        
        # Find who depends on this package (files that import from this package)
        dependents = set()
        
        # Method 1: Check reverse_dependencies for the package name directly
        if package_name in dep_graph.get('reverse_dependencies', {}):
            dependents.update(dep_graph['reverse_dependencies'][package_name])
        
        # Method 2: Check each file's internal deps for this package
        for file_path, file_data in dep_graph['files'].items():
            file_package = str(Path(file_path).parent).replace('\\', '/')
            
            # Don't count same-package dependencies
            if file_package == package_name:
                continue
                
            # Check if this file imports from our package
            internal_imports = file_data.get('internal', [])
            for imp in internal_imports:
                # Check if import matches package name (exact or starts with)
                if imp == package_name or imp.startswith(package_name + '/'):
                    dependents.add(file_path)
                    break
        
        return {
            'files': sorted(package_files),
            'dependents': sorted(list(dependents)),
            'dependencies': sorted(list(internal_packages)),
            'external_dependencies': sorted(list(external_deps))
        }
    
    def _calculate_metrics(self, package_info: Dict, dep_graph: Dict) -> Dict:
        """Calculate package metrics"""
        total_packages = len(set(
            str(Path(f).parent).replace('\\', '/') 
            for f in dep_graph['files'].keys()
        ))
        
        # Afferent coupling (Ca): Number of FILES that depend on this package
        # (not packages, because we want to know impact on individual files)
        afferent = len(package_info['dependents'])
        
        # Efferent coupling (Ce): Number of PACKAGES this package depends on
        efferent = len(package_info['dependencies'])
        
        # Instability (I): Ce / (Ce + Ca)
        # 0 = very stable (hard to change, many depend on it)
        # 1 = very unstable (easy to change, depends on many)
        instability = efferent / (efferent + afferent) if (efferent + afferent) > 0 else 0
        
        # Coupling score (0-100) based on how many files depend on this
        total_files = len(dep_graph['files'])
        coupling_score = int((afferent / total_files * 100)) if total_files > 0 else 0
        
        # Fan-in / Fan-out ratio
        fan_ratio = afferent / efferent if efferent > 0 else afferent
        
        return {
            "afferent_coupling": afferent,  # Files that depend on this package
            "efferent_coupling": efferent,  # Packages this depends on
            "instability": round(instability, 2),
            "coupling_score": coupling_score,
            "fan_ratio": round(fan_ratio, 2),
            "stability_assessment": self._assess_stability(instability, afferent, efferent)
        }
    
    def _assess_stability(self, instability: float, afferent: int, efferent: int) -> str:
        """Assess package stability"""
        if instability < 0.3:
            if afferent > 20:
                return "Very Stable - Widely Used (Change Carefully)"
            else:
                return "Stable - Low Dependencies"
        elif instability < 0.7:
            return "Balanced - Moderate Coupling"
        else:
            if efferent > 10:
                return "Unstable - High Dependencies (Fragile)"
            else:
                return "Flexible - Easy to Change"
    
    def _generate_suggestions(self, package_info: Dict, metrics: Dict) -> List[Dict]:
        """Generate refactoring suggestions"""
        suggestions = []
        
        afferent = metrics['afferent_coupling']
        efferent = metrics['efferent_coupling']
        instability = metrics['instability']
        
        # High afferent coupling
        if afferent > 30:
            suggestions.append({
                "type": "high_coupling",
                "severity": "high",
                "issue": f"{afferent} files depend on this package",
                "recommendation": "This package is critical infrastructure. Consider:\n"
                                "  - Versioning strategy for breaking changes\n"
                                "  - Comprehensive testing before changes\n"
                                "  - Documentation of public API",
                "priority": "critical"
            })
        elif afferent > 15:
            suggestions.append({
                "type": "moderate_coupling",
                "severity": "medium",
                "issue": f"{afferent} files depend on this package",
                "recommendation": "Package is widely used. Ensure backward compatibility.",
                "priority": "high"
            })
        
        # High efferent coupling
        if efferent > 15:
            suggestions.append({
                "type": "high_dependencies",
                "severity": "medium",
                "issue": f"Package depends on {efferent} other packages",
                "recommendation": "High dependency count. Consider:\n"
                                "  - Reducing dependencies through abstraction\n"
                                "  - Splitting into smaller packages\n"
                                "  - Dependency injection for flexibility",
                "priority": "medium"
            })
        
        # Unstable package with high afferent
        if instability > 0.7 and afferent > 10:
            suggestions.append({
                "type": "unstable_but_used",
                "severity": "high",
                "issue": "Package is unstable but many files depend on it",
                "recommendation": "Dangerous combination! This package:\n"
                                "  - Depends on many others (fragile)\n"
                                "  - Is heavily used (changes break many files)\n"
                                "  Recommend: Stabilize by reducing dependencies",
                "priority": "critical"
            })
        
        # God package (too many files)
        if len(package_info['files']) > 15:
            suggestions.append({
                "type": "large_package",
                "severity": "medium",
                "issue": f"Package contains {len(package_info['files'])} files",
                "recommendation": "Consider splitting into smaller, focused packages",
                "priority": "low"
            })
        
        return suggestions
    
    def _rank_all_packages(self, dep_graph: Dict) -> List[Dict]:
        """Rank all packages by coupling"""
        package_stats = defaultdict(lambda: {"dependents": 0, "files": []})
        
        # Collect package statistics
        for pkg, dependents in dep_graph.get('reverse_dependencies', {}).items():
            package_stats[pkg]['dependents'] = len(dependents)
        
        for file_path in dep_graph['files'].keys():
            pkg = str(Path(file_path).parent).replace('\\', '/')
            package_stats[pkg]['files'].append(file_path)
        
        # Rank by dependents count
        rankings = []
        for pkg, stats in package_stats.items():
            if stats['dependents'] > 0 or stats['files']:
                rankings.append({
                    "package": pkg,
                    "dependents": stats['dependents'],
                    "files": len(stats['files'])
                })
        
        # Sort by dependents (descending)
        rankings.sort(key=lambda x: x['dependents'], reverse=True)
        
        return rankings[:10]  # Top 10
    
    def _generate_warnings(self, results: Dict) -> List[str]:
        """Generate warnings based on analysis"""
        warnings = []
        
        coupling = results['metrics']['coupling_score']
        
        if coupling > 60:
            warnings.append(
                f"🔴 CRITICAL: {results['dependents_count']} files depend on this package. "
                f"Changes have MASSIVE impact!"
            )
        elif coupling > 30:
            warnings.append(
                f"⚠️  HIGH COUPLING: {results['dependents_count']} dependents. "
                f"Review API changes carefully."
            )
        
        if results['metrics']['instability'] > 0.8 and results['dependents_count'] > 5:
            warnings.append(
                f"⚠️  UNSTABLE YET USED: Package has {results['dependencies_count']} dependencies "
                f"but {results['dependents_count']} files use it. Risky!"
            )
        
        return warnings


if __name__ == "__main__":
    # Example usage
    from plugin_system import registry
    
    result = registry.run(
        "package-analyzer",
        package_name="olaf/internal/syncer",
        dependency_graph_path="../dependencies.json"
    )
    
    if result.success:
        data = result.data
        print(f"\n✓ Package Analysis: {data['package']}")
        print(f"\nFiles in Package: {data['file_count']}")
        print(f"Dependents: {data['dependents_count']}")
        print(f"Dependencies: {data['dependencies_count']}")
        print(f"\nMetrics:")
        for key, value in data['metrics'].items():
            print(f"  {key}: {value}")
        
        if data['suggestions']:
            print(f"\nSuggestions:")
            for sug in data['suggestions']:
                print(f"\n  [{sug['priority'].upper()}] {sug['type']}")
                print(f"  Issue: {sug['issue']}")
                print(f"  → {sug['recommendation']}")
    else:
        print(f"❌ Error: {result.errors}")
