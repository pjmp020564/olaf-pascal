"""
Python-specific dependency extractor
"""

from pathlib import Path
from typing import List
from tree_sitter import Language, Parser
import tree_sitter_python as tspython

from .base_extractor import BaseExtractor


class PythonExtractor(BaseExtractor):
    """Extract dependencies from Python source files"""
    
    def __init__(self, repo_path: Path):
        super().__init__(repo_path)
        self.parser = Parser(Language(tspython.language()))
    
    def get_file_extensions(self) -> List[str]:
        return ['.py']
    
    def extract_imports(self, file_path: str, source_code: bytes) -> List[str]:
        """Extract import statements from Python AST"""
        tree = self.parser.parse(source_code)
        imports = []
        
        def walk(node):
            # import foo
            if node.type == 'import_statement':
                for child in node.children:
                    if child.type == 'dotted_name':
                        module = source_code[child.start_byte:child.end_byte].decode('utf8')
                        imports.append(module)
            
            # from foo import bar
            elif node.type == 'import_from_statement':
                for child in node.children:
                    if child.type == 'dotted_name':
                        module = source_code[child.start_byte:child.end_byte].decode('utf8')
                        imports.append(module)
                    elif child.type == 'relative_import':
                        # Handle relative imports like "from . import foo"
                        module = source_code[child.start_byte:child.end_byte].decode('utf8')
                        imports.append(module)
            
            for child in node.children:
                walk(child)
        
        walk(tree.root_node)
        return imports
    
    def normalize_import(self, import_path: str, file_path: str) -> str:
        """
        Convert Python module path to directory path.
        Example: "mypackage.submodule" -> "mypackage/submodule"
        """
        # Handle relative imports
        if import_path.startswith('.'):
            file_dir = str(Path(file_path).parent)
            # Count leading dots
            dots = len(import_path) - len(import_path.lstrip('.'))
            rest = import_path.lstrip('.')
            
            # Go up 'dots-1' directories
            current = Path(file_dir)
            for _ in range(dots - 1):
                current = current.parent
            
            if rest:
                result = current / rest.replace('.', '/')
            else:
                result = current
            
            # Make relative to repo
            try:
                return str(result.relative_to(self.repo_path)).replace('\\', '/')
            except ValueError:
                return str(result).replace('\\', '/')
        
        # Convert dots to slashes for absolute imports
        return import_path.replace('.', '/')
    
    def is_internal(self, import_path: str) -> bool:
        """Determine if import is internal (same repo) or external"""
        # Relative imports are always internal
        if import_path.startswith('.'):
            return True
        
        # Check if the module exists in the repo
        first_part = import_path.split('.')[0]
        potential_path = self.repo_path / first_part
        
        # Check if directory exists or if there's a .py file
        if potential_path.exists():
            return True
        if (self.repo_path / f"{first_part}.py").exists():
            return True
        
        # Common external packages
        external_packages = [
            'numpy', 'pandas', 'matplotlib', 'scipy', 'sklearn',
            'django', 'flask', 'fastapi', 'requests', 'pytest',
            'tree_sitter', 'pathlib', 'typing', 'json', 'os',
            'sys', 'abc', 're', 'collections', 'itertools'
        ]
        
        if first_part in external_packages:
            return False
        
        return False  # Default to external if unsure
