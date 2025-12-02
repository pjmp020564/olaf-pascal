"""
Code Structure Extractor Plugin

Extracts structural information from a source file for LLM analysis:
1. Functions with line numbers and size
2. Call graph (who calls what)
3. Imports and dependencies
4. Complexity metrics per function
5. Public vs internal visibility

This plugin does NOT make planning decisions - it just extracts facts.
The LLM in Step 4 will use this data to create a refactoring plan.
"""

from typing import Dict, Any, List, Set
from pathlib import Path
import re
from collections import defaultdict

from plugin_system import Plugin, PluginResult, register_plugin


@register_plugin
class CodeStructureExtractor(Plugin):
    
    @property
    def name(self) -> str:
        return "code-structure-extractor"
    
    @property
    def description(self) -> str:
        return "Extracts structural facts from code for LLM-based refactoring analysis"
    
    def get_required_params(self) -> List[str]:
        return ["target_file"]
    
    def get_optional_params(self) -> Dict[str, Any]:
        return {
            "include_complexity": True,
            "include_comments": False
        }
    
    def analyze(self, target_file: str, include_complexity: bool = True,
                include_comments: bool = False) -> PluginResult:
        
        try:
            # Read the file
            with open(target_file, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
            
            # Extract functions with metadata
            functions = self._extract_functions(content, lines)
            
            if not functions:
                return PluginResult(
                    plugin_name=self.name,
                    success=False,
                    data={},
                    errors=["No functions found in file"]
                )
            
            # Analyze call graph (who calls who)
            call_graph = self._build_call_graph(functions, content)
            
            # Extract imports
            imports = self._extract_imports(content)
            
            # Calculate complexity per function (if requested)
            if include_complexity:
                for func in functions:
                    func['complexity'] = self._calculate_function_complexity(func, content)
            
            results = {
                "file": target_file,
                "language": self._detect_language(target_file),
                "total_lines": len(lines),
                "total_functions": len(functions),
                "functions": functions,
                "call_graph": call_graph,
                "imports": imports,
                "public_api": [f['name'] for f in functions if f['is_public']],
                "internal_helpers": [f['name'] for f in functions if not f['is_public']]
            }
            
            warnings = []
            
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
                errors=[f"File not found: {target_file}"]
            )
        except Exception as e:
            return PluginResult(
                plugin_name=self.name,
                success=False,
                data={},
                errors=[f"Analysis failed: {str(e)}"]
            )
    
    def _extract_functions(self, content: str, lines: List[str]) -> List[Dict]:
        """Extract function definitions with full metadata (language-agnostic)"""
        functions = []
        
        # Detect language from content
        language = self._detect_language_from_content(content)
        
        # Language-specific function patterns
        patterns = {
            'go': r'func\s+(\w+)\s*\([^)]*\)',
            'python': r'def\s+(\w+)\s*\(',
            'java': r'(?:public|private|protected)?\s*(?:static)?\s*\w+\s+(\w+)\s*\(',
            # TypeScript: function declarations, arrow functions, AND class methods
            'typescript': r'(?:export\s+)?(?:public|private|protected)?\s*(?:static)?\s*(?:async\s+)?(?:function\s+(\w+)|(\w+)\s*\([^)]*\)\s*(?::\s*\w+)?\s*{|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\()',
            # JavaScript: function declarations, arrow functions, AND class methods
            'javascript': r'(?:export\s+)?(?:async\s+)?(?:function\s+(\w+)|(\w+)\s*\([^)]*\)\s*{|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\()',
            'rust': r'fn\s+(\w+)\s*\(',
            'csharp': r'(?:public|private|protected)?\s*(?:static)?\s*\w+\s+(\w+)\s*\(',
            'cpp': r'(?:\w+\s+)+(\w+)\s*\([^)]*\)\s*(?:const)?\s*{',
            'c': r'(?:\w+\s+)+(\w+)\s*\([^)]*\)\s*{',
        }
        
        pattern = patterns.get(language, patterns['go'])
        
        for i, match in enumerate(re.finditer(pattern, content)):
            # Extract function name (may be in different capture groups)
            func_name = None
            for group in match.groups():
                if group:
                    func_name = group
                    break
            
            if not func_name:
                continue
            
            # Skip constructors and common non-function patterns
            if func_name in ['if', 'while', 'for', 'switch', 'catch', 'constructor']:
                continue
            
            line_num = content[:match.start()].count('\n') + 1
            start_pos = match.start()
            
            # Determine function end (rough approximation)
            next_matches = list(re.finditer(pattern, content))
            if i < len(next_matches) - 1:
                end_pos = next_matches[i + 1].start()
            else:
                end_pos = len(content)
            
            func_body = content[start_pos:end_pos]
            func_lines = func_body.count('\n') + 1
            
            # Check if public (language-specific rules)
            is_public = self._is_public_function(func_name, match.group(0), language)
            
            functions.append({
                'name': func_name,
                'line_start': line_num,
                'line_end': line_num + func_lines - 1,
                'line_count': func_lines,
                'is_public': is_public,
                'start_pos': start_pos,
                'end_pos': end_pos
            })
        
        return functions
    
    def _detect_language_from_content(self, content: str) -> str:
        """Detect language from file content patterns"""
        if re.search(r'func\s+\w+\s*\(', content):
            return 'go'
        elif re.search(r'def\s+\w+\s*\(', content):
            return 'python'
        elif re.search(r'function\s+\w+|const\s+\w+\s*=\s*\(|interface\s+\w+', content):
            if 'interface' in content or ': ' in content or 'export' in content:
                return 'typescript'
            return 'javascript'
        elif re.search(r'class\s+\w+.*{|public\s+class', content):
            return 'java'
        elif re.search(r'fn\s+\w+\s*\(', content):
            return 'rust'
        elif re.search(r'namespace\s+\w+|using\s+System', content):
            return 'csharp'
        return 'go'  # Default
    
    def _is_public_function(self, func_name: str, full_match: str, language: str) -> bool:
        """Determine if function is public based on language conventions"""
        if language == 'go':
            return func_name[0].isupper()
        elif language in ['typescript', 'javascript']:
            # TypeScript class methods: explicit 'public' or no modifier = public
            # Check for 'private' or 'protected' - if present, it's not public
            if 'private' in full_match or 'protected' in full_match:
                return False
            # 'export' keyword or 'public' keyword or no modifier = public
            return True
        elif language in ['java', 'csharp', 'cpp']:
            # Explicit 'private' or 'protected' = not public
            if 'private' in full_match or 'protected' in full_match:
                return False
            return True  # Default public
        elif language == 'python':
            return not func_name.startswith('_')
        return True  # Default to public
    
    def _extract_imports(self, content: str) -> Dict[str, Any]:
        """Extract import statements and categorize them (language-agnostic)"""
        imports = []
        language = self._detect_language_from_content(content)
        
        if language == 'go':
            # Go import pattern
            import_pattern = r'import\s+(?:\(([^)]+)\)|"([^"]+)")'
            
            for match in re.finditer(import_pattern, content, re.MULTILINE):
                if match.group(1):  # Multi-line import block
                    block = match.group(1)
                    for line in block.split('\n'):
                        import_match = re.search(r'"([^"]+)"', line)
                        if import_match:
                            imports.append(import_match.group(1))
                elif match.group(2):  # Single import
                    imports.append(match.group(2))
        
        elif language in ['typescript', 'javascript']:
            # TypeScript/JavaScript imports
            # import { x } from 'module'
            # import x from 'module'
            # import * as x from 'module'
            # const x = require('module')
            ts_patterns = [
                r"import\s+(?:{[^}]+}|\w+|\*\s+as\s+\w+)\s+from\s+['\"]([^'\"]+)['\"]",
                r"import\s+['\"]([^'\"]+)['\"]",
                r"require\s*\(['\"]([^'\"]+)['\"]\)"
            ]
            
            for pattern in ts_patterns:
                for match in re.finditer(pattern, content):
                    imports.append(match.group(1))
        
        elif language == 'python':
            # Python imports
            py_patterns = [
                r"import\s+(\w+)",
                r"from\s+(\S+)\s+import"
            ]
            
            for pattern in py_patterns:
                for match in re.finditer(pattern, content):
                    imports.append(match.group(1))
        
        elif language == 'java':
            # Java imports
            java_pattern = r"import\s+(?:static\s+)?([^;]+);"
            for match in re.finditer(java_pattern, content):
                imports.append(match.group(1).strip())
        
        elif language == 'rust':
            # Rust use statements
            rust_pattern = r"use\s+([^;]+);"
            for match in re.finditer(rust_pattern, content):
                imports.append(match.group(1).strip())
        
        # Categorize imports
        stdlib = []
        external = []
        internal = []
        
        for imp in imports:
            if language == 'go':
                if '/' not in imp:
                    stdlib.append(imp)
                elif imp.startswith('github.com') or imp.startswith('gitlab.com'):
                    external.append(imp)
                else:
                    internal.append(imp)
            elif language in ['typescript', 'javascript']:
                if imp.startswith('.') or imp.startswith('/'):
                    internal.append(imp)
                elif imp.startswith('@'):
                    external.append(imp)
                else:
                    # Could be stdlib (like 'fs', 'path') or external
                    stdlib.append(imp)
            else:
                # Generic categorization
                if '/' in imp or '.' in imp:
                    external.append(imp)
                else:
                    stdlib.append(imp)
        
        return {
            "total": len(imports),
            "stdlib": stdlib,
            "external": external,
            "internal": internal,
            "all_imports": imports
        }
    
    def _build_call_graph(self, functions: List[Dict], content: str) -> Dict[str, List[str]]:
        """Build call graph showing which functions call which"""
        call_graph = defaultdict(list)
        
        func_names = [f['name'] for f in functions]
        
        # For each function, find what it calls
        for func in functions:
            caller = func['name']
            
            # Find the function body (rough approximation)
            start = func['start_pos']
            # Find end by looking for next function or end of file
            next_funcs = [f for f in functions if f['start_pos'] > start]
            end = next_funcs[0]['start_pos'] if next_funcs else len(content)
            
            func_body = content[start:end]
            
            # Find calls to other functions in this file
            for other_func in func_names:
                if other_func != caller:
                    # Look for function call pattern
                    pattern = r'\b' + re.escape(other_func) + r'\s*\('
                    if re.search(pattern, func_body):
                        call_graph[caller].append(other_func)
        
        return dict(call_graph)
    
    def _calculate_function_complexity(self, func: Dict, content: str) -> Dict[str, Any]:
        """Calculate complexity metrics for a single function"""
        func_body = content[func['start_pos']:func['end_pos']]
        
        # Count decision points (cyclomatic complexity)
        decision_keywords = ['if', 'for', 'switch', 'case', '&&', '||', 'else if']
        complexity = 1  # Base complexity
        for keyword in decision_keywords:
            complexity += func_body.count(keyword)
        
        # Count operators and operands (Halstead)
        operators = len(re.findall(r'[+\-*/%=<>!&|]', func_body))
        operands = len(re.findall(r'\b[a-zA-Z_]\w*\b', func_body))
        
        return {
            "cyclomatic": complexity,
            "operators": operators,
            "operands": operands,
            "halstead_difficulty": (operators * operands) / 100 if operands > 0 else 0
        }
    
    def _detect_language(self, filepath: str) -> str:
        """Detect programming language from file extension"""
        ext = Path(filepath).suffix.lower()
        language_map = {
            '.go': 'go',
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.java': 'java',
            '.cs': 'csharp'
        }
        return language_map.get(ext, 'unknown')


if __name__ == "__main__":
    from plugin_system import registry
    
    result = registry.run(
        "code-structure-extractor",
        target_file="/mnt/c/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/config/seed.go"
    )
    
    if result.success:
        data = result.data
        print(f"\n📋 CODE STRUCTURE: {data['file']}")
        print(f"Language: {data['language']}")
        print(f"Total lines: {data['total_lines']}")
        print(f"Total functions: {data['total_functions']}")
        
        print(f"\n🔵 Public API ({len(data['public_api'])}):")
        for func in data['public_api']:
            print(f"  - {func}")
        
        print(f"\n🔘 Internal Helpers ({len(data['internal_helpers'])}):")
        for func in data['internal_helpers']:
            print(f"  - {func}")
        
        print(f"\n📊 Functions (with details):")
        for func in data['functions']:
            visibility = "PUBLIC" if func['is_public'] else "internal"
            print(f"\n  {func['name']} [{visibility}]")
            print(f"    Lines: {func['line_start']}-{func['line_end']} ({func['line_count']} LOC)")
            if 'complexity' in func:
                print(f"    Complexity: {func['complexity']['cyclomatic']}")
                print(f"    Halstead difficulty: {func['complexity']['halstead_difficulty']:.2f}")
        
        print(f"\n🔗 Call Graph:")
        for caller, callees in data['call_graph'].items():
            print(f"  {caller} → {', '.join(callees) if callees else '(no calls)'}")
        
        print(f"\n📦 Imports:")
        print(f"  Total: {data['imports']['total']}")
        print(f"  Standard library: {len(data['imports']['stdlib'])}")
        print(f"  External packages: {len(data['imports']['external'])}")
        print(f"  Internal packages: {len(data['imports']['internal'])}")
    else:
        print(f"❌ Error: {result.errors}")
