"""
Go-specific dependency extractor
"""

from pathlib import Path
from typing import List
from tree_sitter import Language, Parser
import tree_sitter_go as tsgo

from .base_extractor import BaseExtractor


class GoExtractor(BaseExtractor):
    """Extract dependencies from Go source files"""
    
    def __init__(self, repo_path: Path):
        super().__init__(repo_path)
        self.parser = Parser(Language(tsgo.language()))
        self.detect_module_info()
    
    def get_file_extensions(self) -> List[str]:
        return ['.go']
    
    def detect_module_info(self):
        """Detect Go module name from go.mod"""
        go_mod_path = self.repo_path / 'go.mod'
        if go_mod_path.exists():
            try:
                with open(go_mod_path, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith('module '):
                            self.module_name = line.split('module ', 1)[1].strip()
                            break
            except Exception:
                pass
    
    def extract_imports(self, file_path: str, source_code: bytes) -> List[str]:
        """Extract import statements from Go AST"""
        tree = self.parser.parse(source_code)
        imports = []
        
        def walk(node):
            if node.type == 'import_declaration':
                for child in node.children:
                    if child.type == 'import_spec_list':
                        for spec in child.children:
                            if spec.type == 'import_spec':
                                for spec_child in spec.children:
                                    if spec_child.type == 'interpreted_string_literal':
                                        import_path = source_code[spec_child.start_byte:spec_child.end_byte].decode('utf8')
                                        import_path = import_path.strip('"')
                                        if import_path:
                                            imports.append(import_path)
                    elif child.type == 'import_spec':
                        for spec_child in child.children:
                            if spec_child.type == 'interpreted_string_literal':
                                import_path = source_code[spec_child.start_byte:spec_child.end_byte].decode('utf8')
                                import_path = import_path.strip('"')
                                if import_path:
                                    imports.append(import_path)
            
            for child in node.children:
                walk(child)
        
        walk(tree.root_node)
        return imports
    
    def normalize_import(self, import_path: str, file_path: str) -> str:
        """
        Convert Go module path to relative path.
        Example: "github.com/user/repo/internal/syncer" -> "internal/syncer"
        """
        if self.module_name and import_path.startswith(self.module_name):
            # Strip module prefix to get relative path
            rel_path = import_path[len(self.module_name):].lstrip('/')
            return rel_path
        return import_path
    
    def is_internal(self, import_path: str) -> bool:
        """Determine if import is internal (same repo) or external"""
        # Relative imports are internal
        if import_path.startswith('.') or import_path.startswith('/'):
            return True
        
        # Check if it starts with the detected module name
        if self.module_name and import_path.startswith(self.module_name):
            return True
        
        # Standard library packages (no domain or single word)
        stdlib_packages = [
            'fmt', 'os', 'io', 'net', 'http', 'log', 'sync', 'time', 'context',
            'strings', 'bytes', 'errors', 'encoding', 'database', 'crypto',
            'path', 'bufio', 'flag', 'sort', 'strconv', 'runtime', 'archive',
            'compress', 'testing', 'math', 'reflect', 'regexp', 'unicode'
        ]
        
        first_part = import_path.split('/')[0]
        if first_part in stdlib_packages:
            return False
        
        # No slash means it's likely stdlib
        if '/' not in import_path:
            return False
        
        # External hosting (github, golang.org, etc.)
        external_prefixes = [
            'github.com/',
            'golang.org/',
            'google.golang.org/',
            'gopkg.in/',
        ]
        
        for prefix in external_prefixes:
            if import_path.startswith(prefix) and not import_path.startswith(self.module_name or ''):
                return False
        
        return True
