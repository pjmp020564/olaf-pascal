"""
Test Coverage Analyzer - Find test files and analyze coverage comprehensively

Analyzes test coverage by:
1. Finding all source files and their corresponding test files
2. Detecting test file naming conventions (language-specific)
3. Parsing both source and test files with tree-sitter
4. Matching functions to tests by name analysis
5. Identifying untested functions and orphaned tests
6. Generating detailed coverage reports
"""

import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional
import json
import re

try:
    from .mapper import CodeMapper
    from .config import MapperConfig
except ImportError:
    from mapper import CodeMapper
    from config import MapperConfig


# Test file naming conventions and patterns by language
TEST_CONVENTIONS = {
    'python': {
        'file_patterns': [
            ('test_{}.py', 'tests/'),      # test_module.py in tests/
            ('{}_test.py', 'tests/'),      # module_test.py in tests/
            ('test_{}.py', 'test/'),       # test_module.py in test/
            ('{}_test.py', ''),            # module_test.py same dir
            ('test_{}.py', ''),            # test_module.py same dir
        ],
        'test_function_prefixes': ['test_'],
        'test_class_prefixes': ['Test'],
        'test_imports': ['unittest', 'pytest', 'nose', 'mock'],
    },
    'go': {
        'file_patterns': [
            ('{}_test.go', ''),            # file_test.go same dir
        ],
        'test_function_prefixes': ['Test', 'Benchmark', 'Example'],
        'test_class_prefixes': [],
        'test_imports': ['testing'],
    },
    'java': {
        'file_patterns': [
            ('{}Test.java', 'src/test/java/'),
            ('{}Tests.java', 'src/test/java/'),
            ('Test{}.java', 'src/test/java/'),
        ],
        'test_function_prefixes': ['test'],
        'test_class_prefixes': [],
        'test_imports': ['org.junit', 'org.testng', 'org.mockito'],
    },
    'javascript': {
        'file_patterns': [
            ('{}.test.js', ''),
            ('{}.spec.js', ''),
            ('{}.test.js', '__tests__/'),
            ('{}.spec.js', 'test/'),
        ],
        'test_function_prefixes': ['test', 'it', 'describe'],
        'test_class_prefixes': [],
        'test_imports': ['jest', 'mocha', 'jasmine', 'vitest', 'chai'],
    },
    'typescript': {
        'file_patterns': [
            ('{}.test.ts', ''),
            ('{}.spec.ts', ''),
            ('{}.test.tsx', ''),
            ('{}.spec.tsx', ''),
            ('{}.test.ts', '__tests__/'),
        ],
        'test_function_prefixes': ['test', 'it', 'describe'],
        'test_class_prefixes': [],
        'test_imports': ['jest', 'mocha', 'jasmine', 'vitest'],
    },
    'rust': {
        'file_patterns': [],  # Rust uses #[test] attributes in same file or tests/ dir
        'test_function_prefixes': ['test_'],
        'test_class_prefixes': [],
        'test_imports': [],
    },
    'c': {
        'file_patterns': [
            ('test_{}.c', 'tests/'),
            ('{}_test.c', 'tests/'),
        ],
        'test_function_prefixes': ['test_'],
        'test_class_prefixes': [],
        'test_imports': [],
    },
    'cpp': {
        'file_patterns': [
            ('test_{}.cpp', 'tests/'),
            ('{}_test.cpp', 'tests/'),
            ('{}_test.cc', 'tests/'),
        ],
        'test_function_prefixes': ['test_', 'TEST'],
        'test_class_prefixes': [],
        'test_imports': ['gtest', 'catch', 'boost/test'],
    },
}


class TestCoverageAnalyzer:
    """Analyzes test coverage across a codebase using tree-sitter parsing"""
    
    def __init__(self, config: MapperConfig):
        self.config = config
        self.mapper = CodeMapper(config)
        
    def analyze_coverage(self, paths: List[str]) -> Dict:
        """
        Analyze test coverage for given paths
        
        Returns comprehensive coverage data including:
        - Overall summary statistics
        - Coverage by language and module
        - Detailed file-level coverage
        - Function-level coverage mapping
        - Untested functions list
        - Orphaned tests list
        """
        print("Mapping codebase with tree-sitter...", file=sys.stderr)
        results = self.mapper.map_paths(paths)
        
        # Extract file list from mapper results
        file_list = results.get('files', [])
        
        # Separate source and test files
        source_files = {}
        test_files = {}
        
        for file_result in file_list:
            file_path = file_result['path']
            file_map = file_result['map']
            path = Path(file_path)
            lang = file_result.get('language', '')
            
            if self._is_test_file(path, lang, file_map):
                test_files[file_path] = file_map
            else:
                source_files[file_path] = file_map
        
        print(f"Found {len(source_files)} source files, {len(test_files)} test files", file=sys.stderr)
        
        # Analyze coverage
        coverage_data = []
        by_language = {}
        by_module = {}
        all_untested_functions = []
        all_orphaned_tests = []
        
        # Build language map for source files
        source_langs = {}
        for file_result in file_list:
            if file_result['path'] in source_files:
                source_langs[file_result['path']] = file_result.get('language', '')
        
        for source_path, source_data in source_files.items():
            lang = source_langs.get(source_path, '')
            
            # Find corresponding test file(s)
            test_file = self._find_test_file(Path(source_path), lang, test_files)
            has_test = test_file is not None
            
            # Extract functions from source
            functions = self._extract_functions(source_data)
            functions_count = len(functions)
            
            # Analyze test coverage if test file exists
            tested_functions = []
            untested_functions = []
            test_details = {}
            
            if has_test and test_file in test_files:
                tested_functions, untested_functions, test_details = self._analyze_test_coverage(
                    source_data, test_files[test_file], functions, lang
                )
            else:
                untested_functions = functions
            
            coverage_pct = (len(tested_functions) / functions_count * 100) if functions_count > 0 else 0
            
            # Build file coverage data
            file_coverage = {
                'file': source_path,
                'language': lang,
                'has_test': has_test,
                'test_file': test_file,
                'functions_count': functions_count,
                'tested_count': len(tested_functions),
                'untested_count': len(untested_functions),
                'coverage': round(coverage_pct, 1),
                'tested_functions': tested_functions,
                'untested_functions': untested_functions,
                'test_details': test_details,
            }
            coverage_data.append(file_coverage)
            
            # Track untested functions globally
            for func in untested_functions:
                all_untested_functions.append({
                    'file': source_path,
                    'function': func['name'],
                    'line': func['line'],
                    'type': func['type'],
                    'complexity': self._estimate_complexity(func),
                })
            
            # Aggregate by language
            if lang not in by_language:
                by_language[lang] = {
                    'total_files': 0,
                    'tested_files': 0,
                    'total_functions': 0,
                    'tested_functions': 0,
                }
            by_language[lang]['total_files'] += 1
            by_language[lang]['total_functions'] += functions_count
            by_language[lang]['tested_functions'] += len(tested_functions)
            if has_test:
                by_language[lang]['tested_files'] += 1
            
            # Aggregate by module (directory)
            module = str(Path(source_path).parent)
            if module not in by_module:
                by_module[module] = {
                    'total_files': 0,
                    'tested_files': 0,
                    'total_functions': 0,
                    'tested_functions': 0,
                    'files': [],
                }
            by_module[module]['total_files'] += 1
            by_module[module]['total_functions'] += functions_count
            by_module[module]['tested_functions'] += len(tested_functions)
            if has_test:
                by_module[module]['tested_files'] += 1
            by_module[module]['files'].append(file_coverage)
        
        # Calculate aggregated coverage percentages
        for lang, stats in by_language.items():
            stats['file_coverage'] = round(stats['tested_files'] / stats['total_files'] * 100, 1) if stats['total_files'] > 0 else 0
            stats['function_coverage'] = round(stats['tested_functions'] / stats['total_functions'] * 100, 1) if stats['total_functions'] > 0 else 0
        
        for module, stats in by_module.items():
            stats['file_coverage'] = round(stats['tested_files'] / stats['total_files'] * 100, 1) if stats['total_files'] > 0 else 0
            stats['function_coverage'] = round(stats['tested_functions'] / stats['total_functions'] * 100, 1) if stats['total_functions'] > 0 else 0
        
        # Overall summary
        total_files = len(source_files)
        tested_files = sum(1 for f in coverage_data if f['has_test'])
        total_functions = sum(f['functions_count'] for f in coverage_data)
        tested_functions_count = sum(f['tested_count'] for f in coverage_data)
        
        # PRE-COMPUTE: Top 5 most complex files (by function count)
        top_5_complex = sorted(coverage_data, key=lambda x: x['functions_count'], reverse=True)[:5]
        top_5_analysis = []
        for file_data in top_5_complex:
            top_5_analysis.append({
                'file': file_data['file'],
                'file_name': Path(file_data['file']).name,
                'functions_count': file_data['functions_count'],
                'has_test': file_data['has_test'],
                'test_file': file_data['test_file'],
                'language': file_data['language'],
            })
        
        # PRE-COMPUTE: Modules with 0% coverage (need immediate attention)
        zero_coverage_modules = []
        for module, stats in by_module.items():
            if stats['file_coverage'] == 0 and stats['total_files'] > 0:
                module_name = Path(module).name if module else 'root'
                zero_coverage_modules.append({
                    'module': module,
                    'module_name': module_name,
                    'total_files': stats['total_files'],
                    'total_functions': stats['total_functions'],
                })
        # Sort by total functions (most critical first)
        zero_coverage_modules = sorted(zero_coverage_modules, key=lambda x: x['total_functions'], reverse=True)
        
        return {
            'summary': {
                'total_files': total_files,
                'tested_files': tested_files,
                'untested_files': total_files - tested_files,
                'file_coverage': round(tested_files / total_files * 100, 1) if total_files > 0 else 0,
                'total_functions': total_functions,
                'tested_functions': tested_functions_count,
                'untested_functions': total_functions - tested_functions_count,
                'function_coverage': round(tested_functions_count / total_functions * 100, 1) if total_functions > 0 else 0,
            },
            'by_language': dict(sorted(by_language.items())),
            'by_module': dict(sorted(by_module.items())),
            'files': sorted(coverage_data, key=lambda x: x['coverage']),
            'untested_files': sorted([f['file'] for f in coverage_data if not f['has_test']]),
            'high_priority_untested': sorted(all_untested_functions, key=lambda x: x['complexity'], reverse=True)[:50],
            'top_5_complex_files': top_5_analysis,
            'zero_coverage_modules': zero_coverage_modules,
        }
    
    def _is_test_file(self, path: Path, language: str, file_map: Dict) -> bool:
        """Check if file is a test file based on naming conventions and imports"""
        if language not in TEST_CONVENTIONS:
            return False
        
        conventions = TEST_CONVENTIONS[language]
        
        # Check filename patterns
        for pattern, test_dir in conventions['file_patterns']:
            if '{}' in pattern:
                # Pattern with placeholder
                if test_dir and test_dir.rstrip('/') not in str(path.parent):
                    continue
                
                # Generate regex from pattern
                # First escape all dots, then replace {} placeholder with .*
                regex_pattern = pattern.replace('.', r'\.')  # Escape dots first
                regex_pattern = regex_pattern.replace('{}', '.*')  # Add wildcard for filename
                regex_pattern = f'^{regex_pattern}$'  # Anchor to full filename
                
                if re.match(regex_pattern, path.name):
                    return True
            else:
                # Direct pattern match
                if path.name == pattern:
                    return True
        
        # Check imports for test frameworks
        for imp in file_map.get('imports', []):
            # imp is a string like "import testing" or "from unittest import TestCase"
            for test_import in conventions['test_imports']:
                if test_import in imp:
                    return True
        
        return False
    
    def _find_test_file(self, source_path: Path, language: str, test_files: Dict) -> Optional[str]:
        """Find corresponding test file for a source file"""
        if language not in TEST_CONVENTIONS:
            return None
        
        conventions = TEST_CONVENTIONS[language]
        stem = source_path.stem
        
        # Generate possible test file names
        possible_paths = []
        
        for pattern, test_dir in conventions['file_patterns']:
            if '{}' not in pattern:
                continue
            
            # Replace {} with source file stem
            test_name = pattern.replace('{}', stem)
            
            # Check in same directory
            same_dir_path = source_path.parent / test_name
            possible_paths.append(str(same_dir_path))
            
            # Check in test directory
            if test_dir:
                # Find corresponding test directory
                source_parts = source_path.parts
                for i, part in enumerate(source_parts):
                    if part in ('src', 'lib', 'app'):
                        # Build test path
                        test_parts = list(source_parts[:i]) + [test_dir.rstrip('/')] + list(source_parts[i+1:-1]) + [test_name]
                        test_path = Path(*test_parts)
                        possible_paths.append(str(test_path))
        
        # Search for matching test file
        for test_path_str in test_files.keys():
            test_path = Path(test_path_str)
            
            for possible in possible_paths:
                if str(test_path) == possible or test_path.name == Path(possible).name:
                    return test_path_str
        
        return None
    
    def _extract_functions(self, file_map: Dict) -> List[Dict]:
        """Extract all functions/methods from a file, including methods in classes"""
        functions = []
        
        def extract_from_definitions(definitions: List[Dict]):
            """Recursively extract functions from definitions and their children"""
            for defn in definitions:
                defn_type = defn.get('type', '')
                
                # Function or method declaration
                if defn_type in ('function_declaration', 'method_declaration', 'function', 'method', 'method_definition'):
                    # Extract name from signature or use 'name' field directly
                    name = defn.get('name', '')
                    if not name:
                        # Try to extract from signature
                        sig = defn.get('signature', '')
                        name = self._extract_function_name_from_signature(sig, defn_type)
                    
                    functions.append({
                        'name': name,
                        'line': defn.get('line', 0),
                        'type': defn_type,
                        'signature': defn.get('signature', ''),
                    })
                
                # Recursively process children (e.g., methods inside classes)
                children = defn.get('children', [])
                if children:
                    extract_from_definitions(children)
        
        extract_from_definitions(file_map.get('definitions', []))
        return functions
    
    def _extract_function_name_from_signature(self, signature: str, defn_type: str) -> str:
        """Extract function name from signature string"""
        if not signature:
            return ''
        
        # TypeScript/JavaScript: "async function activate(...)" or "public async activate(): Promise<void>"
        # or "constructor(...)" or "private registerCommands(): void"
        if defn_type in ('method_definition', 'method_declaration'):
            # Method: "public async methodName(): ReturnType" or "private methodName(args)"
            # Remove modifiers: public, private, protected, static, async, readonly
            cleaned = signature
            for modifier in ['public ', 'private ', 'protected ', 'static ', 'async ', 'readonly ', 'abstract ']:
                cleaned = cleaned.replace(modifier, '')
            
            # Handle constructor
            if cleaned.strip().startswith('constructor'):
                return 'constructor'
            
            # Extract name before parenthesis or colon
            if '(' in cleaned:
                before_paren = cleaned.split('(')[0].strip()
                # Take last word (method name)
                if ' ' in before_paren:
                    return before_paren.split()[-1]
                return before_paren
            elif ':' in cleaned:
                before_colon = cleaned.split(':')[0].strip()
                if ' ' in before_colon:
                    return before_colon.split()[-1]
                return before_colon
        
        # TypeScript/JavaScript function: "async function functionName(...)" or "function functionName(...)"
        if 'function ' in signature:
            after_function = signature.split('function ', 1)[1].strip()
            if '(' in after_function:
                return after_function.split('(')[0].strip()
        
        # Go: "func FunctionName(...)" or "func (r *Receiver) MethodName(...)"
        if 'func' in signature:
            # Remove receiver if present: "func (r *Receiver) MethodName" -> "MethodName"
            if ')' in signature and '(' in signature:
                parts = signature.split(')')
                if len(parts) > 1:
                    # After closing paren of receiver
                    remainder = parts[1].strip()
                    if ' ' in remainder:
                        return remainder.split('(')[0].strip()
            
            # No receiver: "func FunctionName(" -> "FunctionName"
            if 'func ' in signature:
                after_func = signature.split('func ', 1)[1].strip()
                if '(' in after_func:
                    return after_func.split('(')[0].strip()
        
        # Python: "def function_name(...)" or "async def function_name(...)"
        if 'def ' in signature:
            after_def = signature.split('def ', 1)[1].strip()
            if '(' in after_def:
                return after_def.split('(')[0].strip()
        
        # Java/C++: "ReturnType methodName(...)" - take last token before '('
        if '(' in signature:
            before_paren = signature.split('(')[0].strip()
            if ' ' in before_paren:
                tokens = before_paren.split()
                return tokens[-1]  # Last token is the function name
            return before_paren
        
        return ''
    
    def _analyze_test_coverage(
        self, 
        source_map: Dict, 
        test_map: Dict, 
        source_functions: List[Dict],
        language: str
    ) -> Tuple[List[Dict], List[Dict], Dict]:
        """
        Analyze which functions are covered by tests
        
        Returns:
            (tested_functions, untested_functions, test_details)
        """
        if language not in TEST_CONVENTIONS:
            return [], source_functions, {}
        
        conventions = TEST_CONVENTIONS[language]
        
        # Extract test functions
        test_functions = []
        for defn in test_map.get('definitions', []):
            if defn.get('type') in ('function_declaration', 'method_declaration', 'function', 'method'):
                name = defn.get('name', '')
                # Check if it's a test function
                is_test = any(name.startswith(prefix) for prefix in conventions['test_function_prefixes'])
                if is_test:
                    test_functions.append({
                        'name': name,
                        'line': defn.get('line', 0),
                        'tests_function': self._extract_tested_function_name(name, language),
                    })
        
        # Match source functions to test functions
        tested = []
        untested = []
        test_mapping = {}
        
        for func in source_functions:
            func_name = func['name']
            matching_tests = []
            
            # Find tests that match this function
            for test_func in test_functions:
                tested_name = test_func['tests_function']
                if tested_name and self._functions_match(func_name, tested_name, language):
                    matching_tests.append(test_func['name'])
            
            if matching_tests:
                tested.append(func)
                test_mapping[func_name] = matching_tests
            else:
                untested.append(func)
        
        return tested, untested, test_mapping
    
    def _extract_tested_function_name(self, test_name: str, language: str) -> Optional[str]:
        """Extract the name of the function being tested from test function name"""
        if language not in TEST_CONVENTIONS:
            return None
        
        conventions = TEST_CONVENTIONS[language]
        
        # Remove test prefixes
        for prefix in conventions['test_function_prefixes']:
            if test_name.startswith(prefix):
                # Remove prefix
                remainder = test_name[len(prefix):]
                
                # Handle different naming conventions
                # test_MyFunction -> MyFunction
                # testMyFunction -> MyFunction
                # test_my_function -> my_function
                
                if remainder:
                    # Convert from snake_case or camelCase
                    if '_' in remainder:
                        return remainder  # test_my_function -> my_function
                    else:
                        # testMyFunction -> MyFunction or myFunction
                        return remainder[0].lower() + remainder[1:] if remainder else None
        
        return None
    
    def _functions_match(self, func_name: str, test_target: str, language: str) -> bool:
        """Check if a function name matches what a test is testing"""
        # Normalize names for comparison
        func_lower = func_name.lower().replace('_', '')
        test_lower = test_target.lower().replace('_', '')
        
        # Direct match
        if func_lower == test_lower:
            return True
        
        # Partial match (test name contains function name)
        if func_lower in test_lower or test_lower in func_lower:
            return True
        
        return False
    
    def _estimate_complexity(self, func: Dict) -> int:
        """Estimate function complexity (simple heuristic based on line count)"""
        # In a real implementation, this would analyze cyclomatic complexity
        # For now, use a simple heuristic
        return 5  # Default medium complexity


def run_test_coverage_analyzer(args) -> int:
    """Run test coverage analysis and output results"""
    config = MapperConfig(
        respect_gitignore=not args.no_gitignore,
        ignore_file=args.ignore_file if not args.no_gitignore else None,
        max_file_size=args.max_file_size,
    )
    
    analyzer = TestCoverageAnalyzer(config)
    paths = args.paths if args.paths else ['.']
    
    results = analyzer.analyze_coverage(paths)
    
    # Determine output location
    if hasattr(args, 'output_dir') and args.output_dir:
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / 'test_coverage_data.json'
    else:
        output_file = None
    
    # Always output JSON (raw data only)
    output = json.dumps(results, indent=2)
    if output_file:
        output_file.write_text(output)
        print(f"✓ Created: {output_file}", file=sys.stderr)
    else:
        print(output)
    
    return 0
