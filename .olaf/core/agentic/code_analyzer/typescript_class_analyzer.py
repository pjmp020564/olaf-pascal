#!/usr/bin/env python3
"""
TypeScript/JavaScript Class Structure Analyzer using Tree-Sitter

Extracts detailed class information:
- Classes and their methods
- Method signatures, parameters, return types
- Access modifiers (public, private, protected)
- Method complexity
- Class dependencies
"""

import json
from pathlib import Path
from typing import Dict, List, Any
from tree_sitter import Language, Parser, Node
import tree_sitter_typescript as tstypescript


class TypeScriptClassAnalyzer:
    """Analyze TypeScript/JavaScript class structure using tree-sitter"""
    
    def __init__(self, source_file: str):
        self.source_file = Path(source_file)
        
        # Use appropriate parser based on file extension
        if self.source_file.suffix in ['.ts', '.tsx']:
            self.parser = Parser(Language(tstypescript.language_typescript()))
        else:  # .js, .jsx
            self.parser = Parser(Language(tstypescript.language_tsx()))  # TSX handles JSX
        
        with open(source_file, 'rb') as f:
            self.source_code = f.read()
        
        self.tree = self.parser.parse(self.source_code)
    
    def analyze(self) -> Dict[str, Any]:
        """Extract complete class structure"""
        
        classes = []
        standalone_functions = []
        imports = self._extract_imports()
        exports = self._extract_exports()
        
        def walk(node: Node):
            if node.type == 'class_declaration' or node.type == 'class':
                class_info = self._analyze_class(node)
                if class_info:
                    classes.append(class_info)
            
            elif node.type == 'function_declaration':
                func_info = self._analyze_function(node)
                if func_info:
                    standalone_functions.append(func_info)
            
            for child in node.children:
                walk(child)
        
        walk(self.tree.root_node)
        
        return {
            "file": str(self.source_file),
            "language": "typescript" if self.source_file.suffix in ['.ts', '.tsx'] else "javascript",
            "total_lines": len(self.source_code.decode('utf-8').split('\n')),
            "imports": imports,
            "exports": exports,
            "classes": classes,
            "standalone_functions": standalone_functions,
            "total_classes": len(classes),
            "total_functions": len(standalone_functions)
        }
    
    def _analyze_class(self, node: Node) -> Dict[str, Any]:
        """Extract detailed information about a class"""
        
        class_name = None
        extends_class = None
        implements_interfaces = []
        methods = []
        properties = []
        
        # Get class name
        for child in node.children:
            if child.type == 'type_identifier' or child.type == 'identifier':
                class_name = self._get_text(child)
                break
        
        if not class_name:
            return None
        
        # Get class body
        for child in node.children:
            if child.type == 'class_body':
                for member in child.children:
                    if member.type == 'method_definition':
                        method_info = self._analyze_method(member)
                        if method_info:
                            methods.append(method_info)
                    
                    elif member.type == 'public_field_definition' or member.type == 'field_definition':
                        prop_info = self._analyze_property(member)
                        if prop_info:
                            properties.append(prop_info)
            
            elif child.type == 'class_heritage':
                # Parse extends/implements
                for heritage_child in child.children:
                    if heritage_child.type == 'extends_clause':
                        for ext_child in heritage_child.children:
                            if ext_child.type == 'type_identifier' or ext_child.type == 'identifier':
                                extends_class = self._get_text(ext_child)
                    
                    elif heritage_child.type == 'implements_clause':
                        for impl_child in heritage_child.children:
                            if impl_child.type == 'type_identifier' or impl_child.type == 'identifier':
                                implements_interfaces.append(self._get_text(impl_child))
        
        # Calculate class metrics
        total_methods = len(methods)
        total_properties = len(properties)
        public_methods = len([m for m in methods if m.get('access_modifier') == 'public'])
        private_methods = len([m for m in methods if m.get('access_modifier') == 'private'])
        
        # Estimate class lines
        start_line = node.start_point[0] + 1
        end_line = node.end_point[0] + 1
        line_count = end_line - start_line + 1
        
        return {
            "name": class_name,
            "type": "class",
            "line_start": start_line,
            "line_end": end_line,
            "line_count": line_count,
            "extends": extends_class,
            "implements": implements_interfaces,
            "methods": methods,
            "properties": properties,
            "metrics": {
                "total_methods": total_methods,
                "total_properties": total_properties,
                "public_methods": public_methods,
                "private_methods": private_methods,
                "complexity_score": self._calculate_class_complexity(methods)
            }
        }
    
    def _analyze_method(self, node: Node) -> Dict[str, Any]:
        """Extract method details"""
        
        method_name = None
        access_modifier = "public"  # Default in TypeScript
        is_static = False
        is_async = False
        parameters = []
        return_type = None
        
        # Parse method structure
        for child in node.children:
            # Access modifiers
            if child.type == 'accessibility_modifier':
                access_modifier = self._get_text(child)
            
            elif child.type == 'static':
                is_static = True
            
            elif child.type == 'async':
                is_async = True
            
            # Method name
            elif child.type == 'property_identifier' or child.type == 'identifier':
                method_name = self._get_text(child)
            
            # Parameters
            elif child.type == 'formal_parameters':
                parameters = self._extract_parameters(child)
            
            # Return type
            elif child.type == 'type_annotation':
                return_type = self._get_text(child).replace(':', '').strip()
            
            # Method body for complexity
            elif child.type == 'statement_block':
                cyclomatic = self._calculate_cyclomatic_complexity(child)
        
        if not method_name:
            return None
        
        start_line = node.start_point[0] + 1
        end_line = node.end_point[0] + 1
        line_count = end_line - start_line + 1
        
        return {
            "name": method_name,
            "access_modifier": access_modifier,
            "is_static": is_static,
            "is_async": is_async,
            "parameters": parameters,
            "return_type": return_type,
            "line_start": start_line,
            "line_end": end_line,
            "line_count": line_count,
            "complexity": {
                "cyclomatic": cyclomatic if 'cyclomatic' in locals() else 1
            }
        }
    
    def _analyze_property(self, node: Node) -> Dict[str, Any]:
        """Extract property/field details"""
        
        prop_name = None
        access_modifier = "public"
        is_static = False
        prop_type = None
        
        for child in node.children:
            if child.type == 'accessibility_modifier':
                access_modifier = self._get_text(child)
            elif child.type == 'static':
                is_static = True
            elif child.type == 'property_identifier':
                prop_name = self._get_text(child)
            elif child.type == 'type_annotation':
                prop_type = self._get_text(child).replace(':', '').strip()
        
        if not prop_name:
            return None
        
        return {
            "name": prop_name,
            "access_modifier": access_modifier,
            "is_static": is_static,
            "type": prop_type
        }
    
    def _analyze_function(self, node: Node) -> Dict[str, Any]:
        """Extract standalone function details"""
        
        func_name = None
        is_async = False
        parameters = []
        
        for child in node.children:
            if child.type == 'identifier':
                func_name = self._get_text(child)
            elif child.type == 'async':
                is_async = True
            elif child.type == 'formal_parameters':
                parameters = self._extract_parameters(child)
        
        if not func_name:
            return None
        
        start_line = node.start_point[0] + 1
        end_line = node.end_point[0] + 1
        
        return {
            "name": func_name,
            "is_async": is_async,
            "parameters": parameters,
            "line_start": start_line,
            "line_end": end_line,
            "line_count": end_line - start_line + 1
        }
    
    def _extract_parameters(self, node: Node) -> List[str]:
        """Extract parameter names from formal_parameters node"""
        params = []
        for child in node.children:
            if child.type == 'required_parameter' or child.type == 'optional_parameter':
                for param_child in child.children:
                    if param_child.type == 'identifier':
                        params.append(self._get_text(param_child))
        return params
    
    def _extract_imports(self) -> Dict[str, List[str]]:
        """Extract import statements"""
        imports = {"external": [], "internal": []}
        
        def walk(node: Node):
            if node.type == 'import_statement':
                for child in node.children:
                    if child.type == 'string':
                        module = self._get_text(child).strip('"').strip("'")
                        if module.startswith('.'):
                            imports["internal"].append(module)
                        else:
                            imports["external"].append(module)
            
            for child in node.children:
                walk(child)
        
        walk(self.tree.root_node)
        return imports
    
    def _extract_exports(self) -> List[str]:
        """Extract exported identifiers"""
        exports = []
        
        def walk(node: Node):
            if node.type == 'export_statement':
                for child in node.children:
                    if child.type == 'class_declaration':
                        for class_child in child.children:
                            if class_child.type == 'type_identifier' or class_child.type == 'identifier':
                                exports.append(self._get_text(class_child))
            
            for child in node.children:
                walk(child)
        
        walk(self.tree.root_node)
        return exports
    
    def _calculate_cyclomatic_complexity(self, node: Node) -> int:
        """Calculate cyclomatic complexity of a method body"""
        complexity = 1
        
        def walk(n: Node):
            nonlocal complexity
            if n.type in ['if_statement', 'for_statement', 'while_statement', 
                         'case_clause', 'catch_clause', 'ternary_expression',
                         'logical_expression']:
                complexity += 1
            
            for child in n.children:
                walk(child)
        
        walk(node)
        return complexity
    
    def _calculate_class_complexity(self, methods: List[Dict]) -> int:
        """Calculate overall class complexity score"""
        if not methods:
            return 0
        
        total_complexity = sum(m.get('complexity', {}).get('cyclomatic', 1) for m in methods)
        avg_complexity = total_complexity / len(methods)
        
        # Weighted score: number of methods + average complexity
        return int(len(methods) * 0.5 + avg_complexity * 0.5)
    
    def _get_text(self, node: Node) -> str:
        """Get text content of a node"""
        return self.source_code[node.start_byte:node.end_byte].decode('utf-8')


def main():
    """Main entry point for testing"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python typescript_class_analyzer.py <source_file>")
        sys.exit(1)
    
    source_file = sys.argv[1]
    
    if not Path(source_file).exists():
        print(f"Error: File not found: {source_file}")
        sys.exit(1)
    
    analyzer = TypeScriptClassAnalyzer(source_file)
    result = analyzer.analyze()
    
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
