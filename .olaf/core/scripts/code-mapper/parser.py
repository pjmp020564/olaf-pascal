"""
Tree-sitter parsing logic
Adapted from Plandex's file_map/map.go
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

# Import tree-sitter language modules with error handling
try:
    import tree_sitter_python as tspython
except ImportError:
    tspython = None

try:
    import tree_sitter_javascript as tsjavascript
except ImportError:
    tsjavascript = None

try:
    import tree_sitter_typescript as tstypescript
except ImportError:
    tstypescript = None

try:
    import tree_sitter_go as tsgo
except ImportError:
    tsgo = None

try:
    import tree_sitter_rust as tsrust
except ImportError:
    tsrust = None

try:
    import tree_sitter_java as tsjava
except ImportError:
    tsjava = None

try:
    import tree_sitter_cpp as tscpp
except ImportError:
    tscpp = None

try:
    import tree_sitter_c as tsc
except ImportError:
    tsc = None

try:
    import tree_sitter_c_sharp as tscsharp
except ImportError:
    tscsharp = None

try:
    import tree_sitter_ruby as tsruby
except ImportError:
    tsruby = None

try:
    import tree_sitter_php as tsphp
except ImportError:
    tsphp = None

try:
    import tree_sitter_bash as tsbash
except ImportError:
    tsbash = None

from tree_sitter import Language, Parser, Node

try:
    from .config import MapperConfig
except ImportError:
    from config import MapperConfig


@dataclass
class Definition:
    """Represents a code definition (function, class, etc.)"""
    type: str  # "function", "class", "method", "variable", etc.
    signature: str  # The signature without implementation
    line: int  # Line number where definition starts
    end_line: int = 0  # Line number where definition ends
    children: List['Definition'] = field(default_factory=list)
    comments: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        result = {
            'type': self.type,
            'signature': self.signature.strip(),
            'line': self.line,
            'end_line': self.end_line,
        }
        if self.children:
            result['children'] = [c.to_dict() for c in self.children]
        if self.comments:
            result['comments'] = self.comments
        return result


@dataclass
class FileMap:
    """Represents a file's code map"""
    definitions: List[Definition] = field(default_factory=list)
    ast_tree: Optional[str] = None  # Full AST representation
    imports: List[str] = field(default_factory=list)  # Import statements
    # Function/method calls made in this file. Each entry is a dict with at least:
    # {"name": str, "line": int, "col": int}
    calls: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        result = {
            'definitions': [d.to_dict() for d in self.definitions]
        }
        if self.ast_tree:
            result['ast'] = self.ast_tree
        if self.imports:
            result['imports'] = self.imports
        if self.calls:
            result['calls'] = self.calls
        return result


class TreeSitterParser:
    """Tree-sitter based parser for multiple languages"""
    
    # Language configurations - populated dynamically
    LANGUAGES = {}
    
    def __init__(self, config: MapperConfig):
        self.config = config
        self.parsers = {}
        self._init_languages()
    
    def _init_languages(self):
        """Initialize available languages based on installed modules"""
        
        # Helper to safely get language function
        def get_lang(module, func_name='language'):
            if module is None:
                return None
            try:
                if hasattr(module, func_name):
                    lang_func = getattr(module, func_name)
                    result = lang_func()
                    # Handle both PyCapsule and Language objects
                    if result is not None:
                        # Try to wrap in Language if it's a PyCapsule
                        try:
                            return Language(result)
                        except (TypeError, AttributeError):
                            # Already a Language object or direct usage
                            return result
                # Try alternative names
                elif hasattr(module, 'language'):
                    result = module.language()
                    try:
                        return Language(result)
                    except (TypeError, AttributeError):
                        return result
            except Exception as e:
                if self.config.verbose:
                    print(f"Error loading language from {module}: {e}")
                return None
            return None
        
        # Register available languages
        lang_map = {
            'python': (tspython, 'language', 'python'),
            'javascript': (tsjavascript, 'language', 'javascript'),
            'typescript': (tstypescript, 'language_typescript', 'typescript'),
            'tsx': (tstypescript, 'language_tsx', 'tsx'),
            'jsx': (tsjavascript, 'language', 'javascript'),
            'go': (tsgo, 'language', 'go'),
            'rust': (tsrust, 'language', 'rust'),
            'java': (tsjava, 'language', 'java'),
            'c': (tsc, 'language', 'c'),
            'cpp': (tscpp, 'language', 'cpp'),
            'csharp': (tscsharp, 'language', 'c_sharp'),
            'ruby': (tsruby, 'language', 'ruby'),
            'php': (tsphp, 'language', 'php'),
            'bash': (tsbash, 'language', 'bash'),
        }
        
        for lang_name, (module, func, internal_name) in lang_map.items():
            if module is not None:
                lang_obj = get_lang(module, func)
                if lang_obj:
                    self.LANGUAGES[lang_name] = (lang_obj, internal_name)
    
    # Node types that represent definitions
    DEFINITION_NODES = {
        'python': {
            'function_definition', 'class_definition', 'decorated_definition',
            'assignment', 'expression_statement'
        },
        'javascript': {
            'function_declaration', 'class_declaration', 'method_definition',
            'variable_declaration', 'lexical_declaration', 'arrow_function',
            'function_expression'
        },
        'typescript': {
            'function_declaration', 'class_declaration', 'method_definition',
            'variable_declaration', 'lexical_declaration', 'arrow_function',
            'interface_declaration', 'type_alias_declaration', 'enum_declaration'
        },
        'go': {
            'function_declaration', 'method_declaration', 'type_declaration',
            'var_declaration', 'const_declaration', 'short_var_declaration'
        },
        'rust': {
            'function_item', 'struct_item', 'enum_item', 'trait_item',
            'impl_item', 'type_item', 'const_item', 'static_item'
        },
        'java': {
            'method_declaration', 'class_declaration', 'interface_declaration',
            'field_declaration', 'constructor_declaration', 'enum_declaration'
        },
        'c': {
            'function_definition', 'struct_specifier', 'enum_specifier',
            'declaration', 'type_definition'
        },
        'cpp': {
            'function_definition', 'class_specifier', 'struct_specifier',
            'enum_specifier', 'declaration', 'type_definition', 'namespace_definition'
        },
        'csharp': {
            'method_declaration', 'class_declaration', 'interface_declaration',
            'property_declaration', 'field_declaration', 'constructor_declaration'
        },
        'ruby': {
            'method', 'class', 'module', 'singleton_method'
        },
        'php': {
            'function_definition', 'class_declaration', 'method_declaration',
            'property_declaration', 'interface_declaration', 'trait_declaration'
        },
        'bash': {
            'function_definition', 'variable_assignment'
        },
    }
    
    # Nodes that contain implementations
    BODY_NODES = {
        'python': {'block', 'suite'},
        'javascript': {'statement_block'},
        'typescript': {'statement_block'},
        'go': {'block'},
        'rust': {'block'},
        'java': {'block'},
        'c': {'compound_statement'},
        'cpp': {'compound_statement'},
        'csharp': {'block'},
        'ruby': {'body_statement'},
        'php': {'compound_statement'},
        'bash': {'compound_statement'},
    }
    
    def __init__(self, config: MapperConfig):
        self.config = config
        self.parsers = {}
    
    def __init__(self, config: MapperConfig):
        self.config = config
        self.parsers = {}
        self._init_languages()
        
    def _get_parser(self, language: str) -> Optional[Parser]:
        """Get or create parser for language"""
        if language not in self.LANGUAGES:
            return None
        
        if language not in self.parsers:
            lang_obj, _ = self.LANGUAGES[language]
            parser = Parser()
            # Try new API first (tree-sitter >= 0.21.0), then fall back to old API
            try:
                parser.language = lang_obj
            except (AttributeError, TypeError):
                try:
                    parser.set_language(lang_obj)
                except Exception:
                    return None
            self.parsers[language] = parser
        
        return self.parsers[language]
    
    def parse_file(self, filename: str, content: bytes, language: str) -> Optional[FileMap]:
        """Parse a file and extract its map"""
        parser = self._get_parser(language)
        if not parser:
            return None
        
        try:
            tree = parser.parse(content)
            if not tree or not tree.root_node:
                return None
            
            definitions = self._extract_definitions(
                tree.root_node,
                content,
                language,
                None
            )
            
            file_map = FileMap(definitions=definitions)
            
            # Include full AST if requested
            if self.config.include_ast:
                file_map.ast_tree = self._format_tree(tree.root_node, content)
            
            # Extract imports and calls for impact analysis
            file_map.imports = self._extract_imports(tree.root_node, content, language)
            file_map.calls = self._extract_calls(tree.root_node, content, language)
            
            return file_map
            
        except Exception as e:
            if self.config.verbose:
                print(f"Error parsing {filename}: {e}")
            return None
    
    def _extract_definitions(
        self,
        node: Node,
        content: bytes,
        language: str,
        parent_node: Optional[Node]
    ) -> List[Definition]:
        """Extract definitions from AST node (recursive)"""
        definitions = []
        
        def_nodes = self.DEFINITION_NODES.get(language, set())
        
        for child in node.children:
            if child.type in def_nodes:
                definition = self._extract_definition(child, content, language, parent_node)
                if definition:
                    definitions.append(definition)
            else:
                # Recurse into non-definition nodes
                definitions.extend(
                    self._extract_definitions(child, content, language, node)
                )
        
        return definitions
    
    def _extract_definition(
        self,
        node: Node,
        content: bytes,
        language: str,
        parent_node: Optional[Node]
    ) -> Optional[Definition]:
        """Extract a single definition from a node"""
        
        # Find the signature (everything before the body)
        signature = self._extract_signature(node, content, language)
        if not signature:
            return None
        
        definition = Definition(
            type=node.type,
            signature=signature,
            line=node.start_point[0] + 1,
            end_line=node.end_point[0] + 1
        )
        
        # Check if this node can have children (classes, interfaces, etc.)
        if self._is_parent_node(node, language):
            # Find body and recurse
            body = self._find_body(node, language)
            if body:
                definition.children = self._extract_definitions(
                    body,
                    content,
                    language,
                    node
                )
        
        # Extract comments if requested
        if self.config.include_comments:
            definition.comments = self._extract_comments(node, content)
        
        return definition
    
    def _extract_signature(self, node: Node, content: bytes, language: str) -> str:
        """Extract signature from a definition node"""
        
        # Find where the body starts
        body = self._find_body(node, language)
        
        if body and body != node:
            # Signature is from start of node to start of body
            start = node.start_byte
            end = body.start_byte
            signature = content[start:end].decode('utf-8', errors='replace')
        else:
            # No body found, use the whole node (might need refinement)
            # Try to find the first child that looks like a body
            for child in node.children:
                if child.type in self.BODY_NODES.get(language, set()):
                    start = node.start_byte
                    end = child.start_byte
                    signature = content[start:end].decode('utf-8', errors='replace')
                    break
            else:
                # Just get the first line or a reasonable portion
                start = node.start_byte
                end = min(node.end_byte, start + 200)  # Limit signature length
                signature = content[start:end].decode('utf-8', errors='replace')
                # Try to cut at a sensible point (newline, brace, etc.)
                if '\n' in signature:
                    signature = signature.split('\n')[0]
        
        return signature.strip()
    
    def _find_body(self, node: Node, language: str) -> Optional[Node]:
        """Find the body/implementation part of a node"""
        body_types = self.BODY_NODES.get(language, set())
        
        # Check named children first
        for field in ['body', 'block', 'suite', 'consequence']:
            child = node.child_by_field_name(field)
            if child:
                return child
        
        # Search children for body nodes
        for child in node.children:
            if child.type in body_types:
                return child
        
        return None
    
    def _is_parent_node(self, node: Node, language: str) -> bool:
        """Check if a node can contain child definitions"""
        parent_types = {
            'python': {'class_definition'},
            'javascript': {'class_declaration'},
            'typescript': {'class_declaration', 'interface_declaration'},
            'go': {'type_declaration'},
            'rust': {'struct_item', 'impl_item', 'trait_item'},
            'java': {'class_declaration', 'interface_declaration'},
            'c': {'struct_specifier'},
            'cpp': {'class_specifier', 'struct_specifier', 'namespace_definition'},
            'csharp': {'class_declaration', 'interface_declaration'},
            'ruby': {'class', 'module'},
            'php': {'class_declaration', 'interface_declaration', 'trait_declaration'},
        }
        
        return node.type in parent_types.get(language, set())
    
    def _extract_comments(self, node: Node, content: bytes) -> List[str]:
        """Extract comments preceding a node"""
        comments = []
        
        # Look at previous siblings for comment nodes
        prev = node.prev_sibling
        while prev:
            if 'comment' in prev.type:
                comment_text = content[prev.start_byte:prev.end_byte].decode('utf-8', errors='replace')
                comments.insert(0, comment_text.strip())
                prev = prev.prev_sibling
            else:
                break
        
        return comments
    
    def _format_tree(self, node: Node, content: bytes, indent: int = 0) -> str:
        """Format tree-sitter AST as human-readable tree"""
        lines = []
        prefix = "  " * indent
        
        # Node info
        node_info = f"{prefix}{node.type}"
        
        # Add field name if this is a named field
        if hasattr(node, 'field_name') and node.field_name:
            node_info = f"{prefix}{node.field_name}: {node.type}"
        
        # Add position
        node_info += f" [{node.start_point[0]}:{node.start_point[1]}-{node.end_point[0]}:{node.end_point[1]}]"
        
        # Add text for leaf nodes or small nodes
        if not node.children or (node.end_byte - node.start_byte) < 50:
            text = content[node.start_byte:node.end_byte].decode('utf-8', errors='ignore')
            # Escape and truncate
            text = text.replace('\n', '\\n').replace('\t', '\\t')
            if len(text) > 50:
                text = text[:47] + "..."
            node_info += f' "{text}"'
        
        lines.append(node_info)
        
        # Recurse into children
        for child in node.children:
            lines.append(self._format_tree(child, content, indent + 1))
        
        return "\n".join(lines)
    
    def _extract_imports(self, node: Node, content: bytes, language: str) -> List[str]:
        """Extract import statements from the AST"""
        imports = []
        
        import_types = {
            'python': {'import_statement', 'import_from_statement'},
            'javascript': {'import_statement'},
            'typescript': {'import_statement'},
            'go': {'import_spec', 'import_declaration'},
            'rust': {'use_declaration'},
            'java': {'import_declaration'},
            # Treat C/C++ includes as imports for impact/indexing purposes
            'c': {'preproc_include'},
            'cpp': {'preproc_include'},
            # C# "using" directives
            'csharp': {'using_directive'},
        }
        
        types = import_types.get(language, set())
        if not types:
            return imports
        
        def walk(n):
            if n.type in types:
                text = content[n.start_byte:n.end_byte].decode('utf-8', errors='ignore')
                # Normalize multi-line imports to single line
                text = ' '.join(text.split())
                imports.append(text)
            for child in n.children:
                walk(child)
        
        walk(node)
        return imports
    
    def _extract_calls(self, node: Node, content: bytes, language: str) -> List[Dict[str, Any]]:
        """Extract function/method calls from the AST.

        Returns a list of call records with name and location, e.g.:
        {"name": "saveUser", "line": 42, "col": 8}
        """
        calls: List[Dict[str, Any]] = []
        
        call_types = {
            'python': 'call',
            'javascript': 'call_expression',
            'typescript': 'call_expression',
            'go': 'call_expression',
            'rust': 'call_expression',
            'java': 'method_invocation',
        }
        
        call_type = call_types.get(language)
        if not call_type:
            return []
        
        def walk(n: Node):
            if n.type == call_type:
                # Try to get the function/method name being called
                func_name = None
                for child in n.children:
                    if child.type in (
                        'identifier', 'attribute', 'field_expression', 'selector_expression'
                    ):
                        text = content[child.start_byte:child.end_byte].decode('utf-8', errors='ignore')
                        # Normalize: collapse whitespace, take first line only
                        text = ' '.join(text.split())
                        # Skip if it's too long (likely a complex expression, not a simple call)
                        if len(text) > 100:
                            continue
                        func_name = text
                        break
                if func_name:
                    calls.append({
                        'name': func_name,
                        'line': n.start_point[0] + 1,
                        'col': n.start_point[1] + 1,
                    })
            for child in n.children:
                walk(child)
        
        walk(node)
        return calls
