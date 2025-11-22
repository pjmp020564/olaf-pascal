"""
Code Analysis Tools for STRAF Agent

Provides intelligent code file reading with semantic chunking based on 
code structure (classes, functions, methods) rather than arbitrary line breaks.

Supports: Python, Java, JavaScript/TypeScript, C#, Go, Rust

USAGE:
    import code_analysis_tools
    
    # Pass as tools to agent
    agent = Agent(tools=[..., code_analysis_tools], ...)
"""

import ast
import re
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging
from rich.console import Console

logger = logging.getLogger(__name__)


class CodeStructureAnalyzer:
    """Analyze code file structure and provide semantic chunks"""
    
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self.language = self._detect_language()
        self.content = None
        self.structure = None
    
    def _detect_language(self) -> str:
        """Detect programming language from file extension"""
        ext_map = {
            '.py': 'python',
            '.java': 'java',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.jsx': 'javascript',
            '.tsx': 'typescript',
            '.cs': 'csharp',
            '.go': 'go',
            '.rs': 'rust',
            '.cpp': 'cpp',
            '.c': 'c',
            '.h': 'c',
            '.hpp': 'cpp'
        }
        return ext_map.get(self.file_path.suffix.lower(), 'unknown')
    
    def analyze(self) -> Dict[str, Any]:
        """Analyze file structure and return metadata + chunks"""
        try:
            self.content = self.file_path.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            # Try with cp1252 fallback
            self.content = self.file_path.read_text(encoding='cp1252')
        
        if self.language == 'python':
            self.structure = self._analyze_python()
        elif self.language in ['java', 'csharp', 'javascript', 'typescript']:
            self.structure = self._analyze_curly_brace_language()
        elif self.language == 'go':
            self.structure = self._analyze_go()
        else:
            self.structure = self._analyze_generic()
        
        return {
            'file_path': str(self.file_path),
            'language': self.language,
            'total_lines': len(self.content.splitlines()),
            'total_size': len(self.content),
            'structure': self.structure
        }
    
    def _analyze_python(self) -> Dict[str, Any]:
        """Parse Python code using AST"""
        try:
            tree = ast.parse(self.content)
            
            classes = []
            functions = []
            imports = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    methods = []
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef):
                            methods.append({
                                'name': item.name,
                                'line_start': item.lineno,
                                'line_end': item.end_lineno,
                                'is_async': isinstance(item, ast.AsyncFunctionDef),
                                'decorator_list': [d.id if isinstance(d, ast.Name) else str(d) for d in item.decorator_list]
                            })
                    
                    classes.append({
                        'name': node.name,
                        'line_start': node.lineno,
                        'line_end': node.end_lineno,
                        'methods': methods,
                        'bases': [b.id if isinstance(b, ast.Name) else str(b) for b in node.bases]
                    })
                
                elif isinstance(node, ast.FunctionDef) and node.col_offset == 0:
                    # Top-level function
                    functions.append({
                        'name': node.name,
                        'line_start': node.lineno,
                        'line_end': node.end_lineno,
                        'is_async': isinstance(node, ast.AsyncFunctionDef),
                        'decorator_list': [d.id if isinstance(d, ast.Name) else str(d) for d in node.decorator_list]
                    })
                
                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    imports.append({
                        'line': node.lineno,
                        'type': 'import' if isinstance(node, ast.Import) else 'from',
                        'module': node.module if isinstance(node, ast.ImportFrom) else None
                    })
            
            return {
                'type': 'python',
                'classes': classes,
                'functions': functions,
                'imports': imports,
                'summary': {
                    'class_count': len(classes),
                    'function_count': len(functions),
                    'import_count': len(imports)
                }
            }
        
        except SyntaxError as e:
            logger.warning(f"Python AST parsing failed: {e}, falling back to regex")
            return self._analyze_python_regex()
    
    def _analyze_python_regex(self) -> Dict[str, Any]:
        """Fallback Python analysis using regex"""
        lines = self.content.splitlines()
        
        classes = []
        functions = []
        
        class_pattern = re.compile(r'^class\s+(\w+)(\(.*\))?:')
        func_pattern = re.compile(r'^(async\s+)?def\s+(\w+)\s*\(')
        method_pattern = re.compile(r'^\s+(async\s+)?def\s+(\w+)\s*\(')
        
        current_class = None
        indent_stack = []
        
        for i, line in enumerate(lines, 1):
            # Detect class
            class_match = class_pattern.match(line)
            if class_match:
                if current_class:
                    current_class['line_end'] = i - 1
                    classes.append(current_class)
                
                current_class = {
                    'name': class_match.group(1),
                    'line_start': i,
                    'line_end': i,
                    'methods': []
                }
                indent_stack = [0]
                continue
            
            # Detect top-level function
            func_match = func_pattern.match(line)
            if func_match and not current_class:
                functions.append({
                    'name': func_match.group(2),
                    'line_start': i,
                    'line_end': i,  # Will be updated
                    'is_async': bool(func_match.group(1))
                })
            
            # Detect method inside class
            if current_class:
                method_match = method_pattern.match(line)
                if method_match:
                    current_class['methods'].append({
                        'name': method_match.group(2),
                        'line_start': i,
                        'line_end': i,
                        'is_async': bool(method_match.group(1))
                    })
        
        if current_class:
            current_class['line_end'] = len(lines)
            classes.append(current_class)
        
        return {
            'type': 'python_regex',
            'classes': classes,
            'functions': functions,
            'summary': {
                'class_count': len(classes),
                'function_count': len(functions)
            }
        }
    
    def _analyze_curly_brace_language(self) -> Dict[str, Any]:
        """Analyze Java, C#, JavaScript, TypeScript using regex"""
        lines = self.content.splitlines()
        
        classes = []
        functions = []
        
        # Patterns for different languages
        class_pattern = re.compile(r'^\s*(public|private|protected)?\s*(static)?\s*class\s+(\w+)')
        interface_pattern = re.compile(r'^\s*(public|private|protected)?\s*interface\s+(\w+)')
        func_pattern = re.compile(r'^\s*(public|private|protected|static|async|function)?\s+\w+\s+(\w+)\s*\(')
        
        brace_stack = []
        current_class = None
        
        for i, line in enumerate(lines, 1):
            # Track braces
            brace_stack.extend(['{'] * line.count('{'))
            brace_stack = brace_stack[:len(brace_stack) - line.count('}')]
            
            # Detect class
            class_match = class_pattern.match(line) or interface_pattern.match(line)
            if class_match:
                name = class_match.group(3) if class_match.lastindex >= 3 else class_match.group(2)
                if current_class and len(brace_stack) <= 1:
                    current_class['line_end'] = i - 1
                    classes.append(current_class)
                
                current_class = {
                    'name': name,
                    'line_start': i,
                    'line_end': i,
                    'methods': []
                }
            
            # Detect method/function
            func_match = func_pattern.match(line)
            if func_match:
                func_name = func_match.group(2)
                if current_class and len(brace_stack) > 0:
                    current_class['methods'].append({
                        'name': func_name,
                        'line_start': i,
                        'line_end': i
                    })
                elif not current_class:
                    functions.append({
                        'name': func_name,
                        'line_start': i,
                        'line_end': i
                    })
        
        if current_class:
            current_class['line_end'] = len(lines)
            classes.append(current_class)
        
        return {
            'type': self.language,
            'classes': classes,
            'functions': functions,
            'summary': {
                'class_count': len(classes),
                'function_count': len(functions)
            }
        }
    
    def _analyze_go(self) -> Dict[str, Any]:
        """Analyze Go code"""
        lines = self.content.splitlines()
        
        structs = []
        functions = []
        
        struct_pattern = re.compile(r'^type\s+(\w+)\s+struct\s*{')
        func_pattern = re.compile(r'^func\s+(\(.*\)\s+)?(\w+)\s*\(')
        
        for i, line in enumerate(lines, 1):
            struct_match = struct_pattern.match(line)
            if struct_match:
                structs.append({
                    'name': struct_match.group(1),
                    'line_start': i,
                    'line_end': i
                })
            
            func_match = func_pattern.match(line)
            if func_match:
                functions.append({
                    'name': func_match.group(2),
                    'line_start': i,
                    'line_end': i,
                    'receiver': func_match.group(1).strip() if func_match.group(1) else None
                })
        
        return {
            'type': 'go',
            'structs': structs,
            'functions': functions,
            'summary': {
                'struct_count': len(structs),
                'function_count': len(functions)
            }
        }
    
    def _analyze_generic(self) -> Dict[str, Any]:
        """Generic analysis for unknown languages"""
        lines = self.content.splitlines()
        
        return {
            'type': 'generic',
            'line_count': len(lines),
            'chunks': self._create_line_chunks(lines, chunk_size=100)
        }
    
    def _create_line_chunks(self, lines: List[str], chunk_size: int = 100) -> List[Dict[str, Any]]:
        """Create chunks based on line count"""
        chunks = []
        for i in range(0, len(lines), chunk_size):
            chunks.append({
                'line_start': i + 1,
                'line_end': min(i + chunk_size, len(lines)),
                'size': min(chunk_size, len(lines) - i)
            })
        return chunks
    
    def get_chunk_content(self, line_start: int, line_end: int, context_lines: int = 3) -> str:
        """Get content for a specific line range with context"""
        lines = self.content.splitlines()
        
        # Add context
        actual_start = max(1, line_start - context_lines)
        actual_end = min(len(lines), line_end + context_lines)
        
        chunk_lines = lines[actual_start - 1:actual_end]
        
        result = f"File: {self.file_path}\n"
        result += f"Lines {actual_start}-{actual_end} (requested: {line_start}-{line_end})\n"
        result += "=" * 80 + "\n"
        
        for i, line in enumerate(chunk_lines, actual_start):
            marker = ">>>" if line_start <= i <= line_end else "   "
            result += f"{marker} {i:4d} | {line}\n"
        
        return result
    
    def get_symbol_content(self, symbol_name: str, symbol_type: str = 'any') -> Optional[str]:
        """Get content for a specific symbol (class, function, method)"""
        if not self.structure:
            self.analyze()
        
        # Search in classes
        if symbol_type in ('any', 'class'):
            for cls in self.structure.get('classes', []):
                if cls['name'] == symbol_name:
                    return self.get_chunk_content(cls['line_start'], cls['line_end'])
                
                # Search in methods
                if symbol_type in ('any', 'method'):
                    for method in cls.get('methods', []):
                        if method['name'] == symbol_name:
                            return self.get_chunk_content(method['line_start'], method['line_end'])
        
        # Search in functions
        if symbol_type in ('any', 'function'):
            for func in self.structure.get('functions', []):
                if func['name'] == symbol_name:
                    return self.get_chunk_content(func['line_start'], func['line_end'])
        
        return None




# Module-level tool functions (Strands pattern)

def analyze_code_structure(console: Console, file_path: str) -> List[str]:
    """
    Analyze code file structure and return a map of classes, functions, and methods.
    
    Use this tool to get an overview of a large code file before reading specific parts.
    Returns a structured map showing:
    - Classes and their methods
    - Top-level functions
    - Line ranges for each symbol
    
    Args:
        console: Rich console for output (Strands requirement)
        file_path: Absolute path to the code file
    
    Returns:
        List of formatted structure information lines
    """
    try:
        analyzer = CodeStructureAnalyzer(file_path)
        result = analyzer.analyze()
        
        output_lines = []
        output_lines.append(f"# Code Structure: {result['file_path']}")
        output_lines.append("")
        output_lines.append(f"**Language**: {result['language']}")
        output_lines.append(f"**Total Lines**: {result['total_lines']:,}")
        output_lines.append(f"**File Size**: {result['total_size']:,} bytes")
        output_lines.append("")
        
        structure = result['structure']
        
        # Classes
        if 'classes' in structure and structure['classes']:
            output_lines.append(f"## Classes ({len(structure['classes'])})")
            output_lines.append("")
            for cls in structure['classes']:
                output_lines.append(f"### `{cls['name']}` (lines {cls['line_start']}-{cls['line_end']})")
                if cls.get('methods'):
                    output_lines.append(f"  Methods ({len(cls['methods'])}):")
                    for method in cls['methods']:
                        async_marker = " [async]" if method.get('is_async') else ""
                        output_lines.append(f"  - `{method['name']}`{async_marker} (lines {method['line_start']}-{method['line_end']})")
                output_lines.append("")
        
        # Functions
        if 'functions' in structure and structure['functions']:
            output_lines.append(f"## Functions ({len(structure['functions'])})")
            output_lines.append("")
            for func in structure['functions']:
                async_marker = " [async]" if func.get('is_async') else ""
                output_lines.append(f"- `{func['name']}`{async_marker} (lines {func['line_start']}-{func['line_end']})")
            output_lines.append("")
        
        # Summary
        if 'summary' in structure:
            output_lines.append("## Summary")
            for key, value in structure['summary'].items():
                output_lines.append(f"- {key.replace('_', ' ').title()}: {value}")
        
        return output_lines
    
    except Exception as e:
        return [f"Error analyzing code structure: {str(e)}"]


def read_code_symbol(console: Console, file_path: str, symbol_name: str, symbol_type: str = 'any') -> List[str]:
    """
    Read a specific class, function, or method from a code file.
    
    Use this after analyze_code_structure to read specific symbols.
    Much more efficient than reading entire large files.
    
    Args:
        console: Rich console for output (Strands requirement)
        file_path: Absolute path to the code file
        symbol_name: Name of the class, function, or method to read
        symbol_type: Type of symbol ('class', 'function', 'method', or 'any')
    
    Returns:
        List of code lines for the specified symbol
    """
    try:
        analyzer = CodeStructureAnalyzer(file_path)
        analyzer.analyze()
        
        content = analyzer.get_symbol_content(symbol_name, symbol_type)
        
        if content:
            return content.split('\n')
        else:
            return [f"Symbol '{symbol_name}' not found in {file_path}"]
    
    except Exception as e:
        return [f"Error reading symbol: {str(e)}"]


def read_code_lines(console: Console, file_path: str, line_start: int, line_end: int, context: int = 3) -> List[str]:
    """
    Read specific line range from a code file with context.
    
    Args:
        console: Rich console for output (Strands requirement)
        file_path: Absolute path to the code file
        line_start: Starting line number (1-indexed)
        line_end: Ending line number (inclusive)
        context: Number of context lines before/after (default: 3)
    
    Returns:
        List of code lines for the specified range
    """
    try:
        analyzer = CodeStructureAnalyzer(file_path)
        analyzer.analyze()
        
        return analyzer.get_chunk_content(line_start, line_end, context).split('\n')
    
    except Exception as e:
        return [f"Error reading lines: {str(e)}"]


# ============================================================================
# TOOL CREATION FUNCTIONS (for Strands Agent registration)
# ============================================================================

def create_code_structure_analyzer_tool():
    """Create a code structure analysis tool for Strands agent"""
    from strands import tool
    
    @tool
    def analyze_code_structure(file_path: str) -> str:
        """
        Analyze code file structure and return overview of classes, functions, and methods.
        
        Use this BEFORE reading large code files to understand their structure.
        Much more efficient than reading entire files.
        
        Args:
            file_path: Absolute path to the code file to analyze
        
        Returns:
            Markdown-formatted structure overview with classes, methods, functions, and line ranges
        """
        try:
            analyzer = CodeStructureAnalyzer(file_path)
            result = analyzer.analyze()
            
            output_lines = []
            output_lines.append(f"# Code Structure: {result['file_path']}")
            output_lines.append("")
            output_lines.append(f"**Language**: {result['language']}")
            output_lines.append(f"**Total Lines**: {result['total_lines']:,}")
            output_lines.append(f"**File Size**: {result['total_size']:,} bytes")
            output_lines.append("")
            
            structure = result['structure']
            
            # Classes
            if 'classes' in structure and structure['classes']:
                output_lines.append(f"## Classes ({len(structure['classes'])})")
                output_lines.append("")
                for cls in structure['classes']:
                    output_lines.append(f"### `{cls['name']}` (lines {cls['line_start']}-{cls['line_end']})")
                    if cls.get('methods'):
                        output_lines.append(f"  Methods ({len(cls['methods'])}):")
                        for method in cls['methods']:
                            async_marker = " [async]" if method.get('is_async') else ""
                            output_lines.append(f"  - `{method['name']}`{async_marker} (lines {method['line_start']}-{method['line_end']})")
                    output_lines.append("")
            
            # Functions
            if 'functions' in structure and structure['functions']:
                output_lines.append(f"## Functions ({len(structure['functions'])})")
                output_lines.append("")
                for func in structure['functions']:
                    async_marker = " [async]" if func.get('is_async') else ""
                    output_lines.append(f"- `{func['name']}`{async_marker} (lines {func['line_start']}-{func['line_end']})")
                output_lines.append("")
            
            # Summary
            if 'summary' in structure:
                output_lines.append("## Summary")
                for key, value in structure['summary'].items():
                    output_lines.append(f"- {key.replace('_', ' ').title()}: {value}")
            
            return "\n".join(output_lines)
        
        except Exception as e:
            return f"Error analyzing code structure: {str(e)}"
    
    return analyze_code_structure


def create_code_symbol_reader_tool():
    """Create a code symbol reader tool for Strands agent"""
    from strands import tool
    
    @tool
    def read_code_symbol(file_path: str, symbol_name: str, symbol_type: str = 'any') -> str:
        """
        Read a specific class, function, or method from a code file.
        
        Use this after analyze_code_structure to read specific symbols.
        Much more efficient than reading entire large files.
        
        Args:
            file_path: Absolute path to the code file
            symbol_name: Name of the class, function, or method to read
            symbol_type: Type of symbol ('class', 'function', 'method', or 'any')
        
        Returns:
            Code content for the specified symbol
        """
        try:
            analyzer = CodeStructureAnalyzer(file_path)
            analyzer.analyze()
            
            content = analyzer.get_symbol_content(symbol_name, symbol_type)
            
            if content:
                return content
            else:
                return f"Symbol '{symbol_name}' not found in {file_path}"
        
        except Exception as e:
            return f"Error reading symbol: {str(e)}"
    
    return read_code_symbol


def create_code_lines_reader_tool():
    """Create a code lines reader tool for Strands agent"""
    from strands import tool
    
    @tool
    def read_code_lines(file_path: str, line_start: int, line_end: int, context: int = 3) -> str:
        """
        Read specific line range from a code file with context.
        
        Args:
            file_path: Absolute path to the code file
            line_start: Starting line number (1-indexed)
            line_end: Ending line number (inclusive)
            context: Number of context lines before/after (default: 3)
        
        Returns:
            Code content for the specified line range with context
        """
        try:
            analyzer = CodeStructureAnalyzer(file_path)
            analyzer.analyze()
            
            return analyzer.get_chunk_content(line_start, line_end, context)
        
        except Exception as e:
            return f"Error reading lines: {str(e)}"
    
    return read_code_lines


# Export the tool creation functions
__all__ = [
    'CodeStructureAnalyzer',
    'create_code_structure_analyzer_tool',
    'create_code_symbol_reader_tool',
    'create_code_lines_reader_tool'
]

