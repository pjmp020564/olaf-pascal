"""
Monolith Detector Plugin

Analyzes files to detect if they're too complex and suggests extractions:
- Too many lines
- Too many functions/classes
- Low cohesion (unrelated responsibilities)
- High coupling (too many dependencies)
"""

from typing import Dict, Any, List, Tuple
from pathlib import Path
import re
from plugin_system import Plugin, PluginResult, register_plugin


@register_plugin
class MonolithDetector(Plugin):
    
    @property
    def name(self) -> str:
        return "monolith-detector"
    
    @property
    def description(self) -> str:
        return "Detects overly complex files and suggests refactoring"
    
    def get_required_params(self) -> List[str]:
        return ["target_file"]
    
    def get_optional_params(self) -> Dict[str, Any]:
        return {
            "max_lines": 500,
            "max_functions": 20,
            "max_dependencies": 15,
            "suggest_extractions": True
        }
    
    def analyze(self, target_file: str, max_lines: int = 500,
                max_functions: int = 20, max_dependencies: int = 15,
                suggest_extractions: bool = True) -> PluginResult:
        
        try:
            file_path = Path(target_file)
            
            if not file_path.exists():
                return PluginResult(
                    plugin_name=self.name,
                    success=False,
                    data={},
                    errors=[f"File not found: {target_file}"]
                )
            
            # Read file
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
            
            # Detect language
            language = self._detect_language(file_path)
            
            # Run complexity analysis
            metrics = {
                "file": str(file_path),
                "language": language,
                "total_lines": len(lines),
                "code_lines": self._count_code_lines(lines, language),
                "functions": self._extract_functions(content, language),
                "classes": self._extract_classes(content, language),
                "imports": self._count_imports(content, language),
                "complexity_score": 0
            }
            
            # Calculate complexity score
            metrics["complexity_score"] = self._calculate_complexity(metrics, {
                "max_lines": max_lines,
                "max_functions": max_functions,
                "max_dependencies": max_dependencies
            })
            
            # Determine if it's a monolith
            is_monolith = (
                metrics["code_lines"] > max_lines or
                len(metrics["functions"]) > max_functions or
                metrics["imports"] > max_dependencies or
                metrics["complexity_score"] > 70
            )
            
            # Generate refactoring suggestions
            suggestions = []
            if suggest_extractions and is_monolith:
                suggestions = self._generate_extraction_suggestions(metrics, {
                    "max_lines": max_lines,
                    "max_functions": max_functions,
                    "max_dependencies": max_dependencies
                })
            
            results = {
                "is_monolith": is_monolith,
                "metrics": metrics,
                "suggestions": suggestions,
                "refactoring_priority": self._assess_priority(metrics["complexity_score"])
            }
            
            warnings = []
            if is_monolith:
                warnings.append(
                    f"⚠️  File is overly complex (complexity: {metrics['complexity_score']}/100). "
                    f"Consider refactoring."
                )
            
            return PluginResult(
                plugin_name=self.name,
                success=True,
                data=results,
                warnings=warnings
            )
            
        except Exception as e:
            return PluginResult(
                plugin_name=self.name,
                success=False,
                data={},
                errors=[f"Analysis failed: {str(e)}"]
            )
    
    def _detect_language(self, file_path: Path) -> str:
        """Detect programming language from file extension"""
        ext = file_path.suffix
        mapping = {
            '.go': 'go',
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.java': 'java',
            '.cpp': 'cpp',
            '.c': 'c'
        }
        return mapping.get(ext, 'unknown')
    
    def _count_code_lines(self, lines: List[str], language: str) -> int:
        """Count non-blank, non-comment lines"""
        code_lines = 0
        in_block_comment = False
        
        for line in lines:
            stripped = line.strip()
            
            # Skip blank lines
            if not stripped:
                continue
            
            # Handle block comments
            if language in ['go', 'javascript', 'typescript', 'java', 'cpp', 'c']:
                if '/*' in stripped:
                    in_block_comment = True
                if '*/' in stripped:
                    in_block_comment = False
                    continue
                if in_block_comment:
                    continue
                if stripped.startswith('//'):
                    continue
            
            elif language == 'python':
                if stripped.startswith('#'):
                    continue
                if '"""' in stripped or "'''" in stripped:
                    continue
            
            code_lines += 1
        
        return code_lines
    
    def _extract_functions(self, content: str, language: str) -> List[Dict]:
        """Extract function definitions"""
        functions = []
        
        patterns = {
            'go': r'func\s+(\w+)\s*\(',
            'python': r'def\s+(\w+)\s*\(',
            'javascript': r'function\s+(\w+)\s*\(|const\s+(\w+)\s*=\s*\(',
            'typescript': r'function\s+(\w+)\s*\(|const\s+(\w+)\s*=\s*\(',
        }
        
        pattern = patterns.get(language)
        if not pattern:
            return []
        
        for match in re.finditer(pattern, content, re.MULTILINE):
            func_name = match.group(1) or match.group(2)
            if func_name:
                # Count lines in function (simplified)
                start = content[:match.start()].count('\n')
                functions.append({
                    "name": func_name,
                    "line": start + 1
                })
        
        return functions
    
    def _extract_classes(self, content: str, language: str) -> List[Dict]:
        """Extract class definitions"""
        classes = []
        
        patterns = {
            'go': r'type\s+(\w+)\s+struct',
            'python': r'class\s+(\w+)',
            'javascript': r'class\s+(\w+)',
            'typescript': r'class\s+(\w+)',
            'java': r'class\s+(\w+)',
        }
        
        pattern = patterns.get(language)
        if not pattern:
            return []
        
        for match in re.finditer(pattern, content, re.MULTILINE):
            class_name = match.group(1)
            start = content[:match.start()].count('\n')
            classes.append({
                "name": class_name,
                "line": start + 1
            })
        
        return classes
    
    def _count_imports(self, content: str, language: str) -> int:
        """Count import statements"""
        patterns = {
            'go': r'import\s+',
            'python': r'(import\s+|from\s+\w+\s+import)',
            'javascript': r'(import\s+|require\s*\()',
            'typescript': r'(import\s+|require\s*\()',
        }
        
        pattern = patterns.get(language)
        if not pattern:
            return 0
        
        return len(re.findall(pattern, content))
    
    def _calculate_complexity(self, metrics: Dict, thresholds: Dict) -> int:
        """Calculate complexity score (0-100)"""
        score = 0
        
        # Lines complexity (0-30 points)
        line_ratio = metrics["code_lines"] / thresholds["max_lines"]
        score += min(30, line_ratio * 30)
        
        # Function count complexity (0-30 points)
        func_ratio = len(metrics["functions"]) / thresholds["max_functions"]
        score += min(30, func_ratio * 30)
        
        # Import complexity (0-20 points)
        import_ratio = metrics["imports"] / thresholds["max_dependencies"]
        score += min(20, import_ratio * 20)
        
        # Class complexity (0-20 points)
        if len(metrics["classes"]) > 5:
            score += min(20, (len(metrics["classes"]) / 5) * 20)
        
        return int(score)
    
    def _assess_priority(self, complexity_score: int) -> str:
        """Assess refactoring priority"""
        if complexity_score < 40:
            return "low"
        elif complexity_score < 70:
            return "medium"
        elif complexity_score < 85:
            return "high"
        else:
            return "critical"
    
    def _generate_extraction_suggestions(self, metrics: Dict, thresholds: Dict) -> List[Dict]:
        """Generate specific refactoring suggestions"""
        suggestions = []
        
        # Too many lines
        if metrics["code_lines"] > thresholds["max_lines"]:
            suggestions.append({
                "type": "split_file",
                "reason": f"File has {metrics['code_lines']} lines (max: {thresholds['max_lines']})",
                "action": "Split into multiple files by responsibility",
                "priority": "high"
            })
        
        # Too many functions
        if len(metrics["functions"]) > thresholds["max_functions"]:
            # Group functions by name patterns (simplified grouping)
            function_groups = self._group_functions_by_prefix(metrics["functions"])
            
            for prefix, funcs in function_groups.items():
                if len(funcs) >= 3:
                    suggestions.append({
                        "type": "extract_module",
                        "reason": f"Found {len(funcs)} functions with '{prefix}' prefix",
                        "action": f"Extract to separate module: {prefix}_utils.{metrics['language']}",
                        "functions": [f["name"] for f in funcs],
                        "priority": "medium"
                    })
        
        # Too many imports
        if metrics["imports"] > thresholds["max_dependencies"]:
            suggestions.append({
                "type": "reduce_dependencies",
                "reason": f"File has {metrics['imports']} imports (max: {thresholds['max_dependencies']})",
                "action": "Review and remove unused imports, or split file",
                "priority": "medium"
            })
        
        # Multiple classes in one file
        if len(metrics["classes"]) > 3:
            for cls in metrics["classes"]:
                suggestions.append({
                    "type": "extract_class",
                    "reason": f"Multiple classes in one file",
                    "action": f"Move class '{cls['name']}' to separate file",
                    "class_name": cls["name"],
                    "priority": "low"
                })
        
        return suggestions
    
    def _group_functions_by_prefix(self, functions: List[Dict]) -> Dict[str, List[Dict]]:
        """Group functions by common prefix (e.g., 'get', 'create', 'handle')"""
        groups = {}
        
        for func in functions:
            # Extract prefix (first word before camelCase or underscore)
            name = func["name"]
            prefix = re.match(r'^([a-z]+)', name.lower())
            if prefix:
                prefix_str = prefix.group(1)
                if prefix_str not in groups:
                    groups[prefix_str] = []
                groups[prefix_str].append(func)
        
        # Only return groups with 3+ functions
        return {k: v for k, v in groups.items() if len(v) >= 3}


if __name__ == "__main__":
    # Example usage
    from plugin_system import registry
    
    result = registry.run(
        "monolith-detector",
        target_file="app/server/handlers/accounts.go",
        max_lines=300,
        max_functions=15
    )
    
    print(f"\n✓ Monolith detection complete")
    print(f"Is Monolith: {result.data['is_monolith']}")
    print(f"Complexity Score: {result.data['metrics']['complexity_score']}/100")
    print(f"Priority: {result.data['refactoring_priority']}")
    
    if result.data['suggestions']:
        print(f"\n📋 Refactoring Suggestions ({len(result.data['suggestions'])}):")
        for sug in result.data['suggestions'][:5]:
            print(f"\n  {sug['type'].upper()}:")
            print(f"    Reason: {sug['reason']}")
            print(f"    Action: {sug['action']}")
            print(f"    Priority: {sug['priority']}")
