"""
JavaScript/TypeScript-specific dependency extractor
"""

from pathlib import Path
from typing import List
from tree_sitter import Language, Parser
import tree_sitter_javascript as tsjavascript

from .base_extractor import BaseExtractor


class JavaScriptExtractor(BaseExtractor):
    """Extract dependencies from JavaScript/TypeScript source files"""
    
    def __init__(self, repo_path: Path):
        super().__init__(repo_path)
        self.parser = Parser(Language(tsjavascript.language()))
    
    def get_file_extensions(self) -> List[str]:
        return ['.js', '.ts', '.jsx', '.tsx']
    
    def extract_imports(self, file_path: str, source_code: bytes) -> List[str]:
        """Extract import statements from JavaScript AST"""
        tree = self.parser.parse(source_code)
        imports = []
        
        def walk(node):
            # import foo from 'bar'
            # import { x } from 'bar'
            if node.type == 'import_statement':
                for child in node.children:
                    if child.type == 'string':
                        module = source_code[child.start_byte:child.end_byte].decode('utf8')
                        module = module.strip('"').strip("'")
                        if module:
                            imports.append(module)
            
            # const x = require('foo')
            elif node.type == 'call_expression':
                if len(node.children) >= 2:
                    func = node.children[0]
                    if func.type == 'identifier':
                        func_name = source_code[func.start_byte:func.end_byte].decode('utf8')
                        if func_name == 'require':
                            args = node.children[1]
                            if args.type == 'arguments':
                                for arg in args.children:
                                    if arg.type == 'string':
                                        module = source_code[arg.start_byte:arg.end_byte].decode('utf8')
                                        module = module.strip('"').strip("'")
                                        if module:
                                            imports.append(module)
            
            for child in node.children:
                walk(child)
        
        walk(tree.root_node)
        return imports
    
    def normalize_import(self, import_path: str, file_path: str) -> str:
        """
        Convert JS import path to directory path.
        Example: "./utils/helper" -> "utils/helper"
        Example: "../shared/config" -> "shared/config"
        """
        # Handle relative imports
        if import_path.startswith('./') or import_path.startswith('../'):
            file_dir = Path(file_path).parent
            resolved = (file_dir / import_path).resolve()
            
            try:
                rel_path = resolved.relative_to(self.repo_path.resolve())
                return str(rel_path).replace('\\', '/')
            except ValueError:
                return import_path.lstrip('./')
        
        return import_path
    
    def is_internal(self, import_path: str) -> bool:
        """Determine if import is internal (same repo) or external"""
        # Relative imports are internal
        if import_path.startswith('.'):
            return True
        
        # Absolute paths starting with @ might be internal aliases
        if import_path.startswith('@/'):
            return True
        
        # Node modules (no ./ or ../)
        if not import_path.startswith('.') and not import_path.startswith('/'):
            # Check if it's a node_modules package
            common_external = [
                'react', 'vue', 'angular', 'lodash', 'axios', 'express',
                'next', 'gatsby', 'webpack', 'babel', 'typescript'
            ]
            first_part = import_path.split('/')[0]
            if first_part in common_external or first_part.startswith('@'):
                return False
        
        # Check if path exists in repo
        potential_path = self.repo_path / import_path
        if potential_path.exists():
            return True
        
        # Try with common extensions
        for ext in ['.js', '.ts', '.jsx', '.tsx']:
            if (potential_path.parent / f"{potential_path.name}{ext}").exists():
                return True
        
        return False
