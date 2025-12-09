"""
Output formatters for different formats
"""

import json
import os
from typing import Dict, Any, List


class Formatter:
    """Base formatter class"""
    
    def format(self, results: Dict[str, Any]) -> str:
        """Format results"""
        raise NotImplementedError


class JSONFormatter(Formatter):
    """JSON output formatter"""
    
    def format(self, results: Dict[str, Any]) -> str:
        return json.dumps(results, indent=2, ensure_ascii=False)


class TextFormatter(Formatter):
    """Plain text output formatter"""
    
    def format(self, results: Dict[str, Any]) -> str:
        lines = []
        
        for file_info in results['files']:
            lines.append(f"\n{file_info['path']}:")
            lines.append(f"  Language: {file_info['language']}")
            lines.append(f"  Size: {file_info['size']} bytes")
            lines.append("")
            
            definitions = file_info['map']['definitions']
            lines.extend(self._format_definitions(definitions, indent=2))
        
        lines.append(f"\nTotal files processed: {results['total_files']}")
        
        return "\n".join(lines)
    
    def _format_definitions(self, definitions: List[Dict], indent: int = 0) -> List[str]:
        """Format definitions recursively"""
        lines = []
        prefix = " " * indent
        
        for defn in definitions:
            # Format signature (trim to reasonable length)
            sig = defn['signature'].replace('\n', ' ').strip()
            if len(sig) > 100:
                sig = sig[:97] + "..."
            
            # Format line range
            line_info = f"lines {defn['line']}-{defn['end_line']}" if defn.get('end_line', 0) > defn['line'] else f"line {defn['line']}"
            
            lines.append(f"{prefix}{defn['type']}: {sig} ({line_info})")
            
            # Format comments if present
            if 'comments' in defn and defn['comments']:
                for comment in defn['comments']:
                    lines.append(f"{prefix}  // {comment}")
            
            # Recurse into children
            if 'children' in defn and defn['children']:
                lines.extend(self._format_definitions(defn['children'], indent + 2))
        
        return lines


class IndexMarkdownFormatter(Formatter):
    """Concise Markdown index for repo discovery (LLM-friendly)."""

    def format(self, results: Dict[str, Any]) -> str:
        lines: List[str] = ["# Code Map Index", ""]

        files = results.get('files', [])

        # Try to infer a common root path so file paths can be shown relative
        file_paths = [f.get('path', '') for f in files if f.get('path')]
        common_root = ""
        if file_paths:
            try:
                common_root = os.path.commonpath(file_paths)
            except Exception:
                common_root = ""

        if common_root:
            lines.append(f"**Project root:** {common_root}")
        lines.append(f"**Total files:** {results.get('total_files', len(files))}")
        lines.append("")

        for file_info in files:
            path = file_info['path']
            # Prefer paths relative to the inferred project root for readability
            if common_root:
                try:
                    rel_path = os.path.relpath(path, common_root)
                except Exception:
                    rel_path = path
            else:
                rel_path = path
            lang = file_info.get('language', 'unknown')
            size = file_info.get('size', 0)

            lines.append(f"## {rel_path} ({lang}, {size} bytes)")

            fmap = file_info.get('map', {})
            defs = fmap.get('definitions', [])
            imports = fmap.get('imports', [])
            calls = fmap.get('calls', [])

            # Definitions: show a short list: type + inferred name + line
            if defs:
                lines.append("- **defs:** " + self._format_defs_brief(defs))
            else:
                lines.append("- **defs:** _none_")

            # Imports: brief, normalized, deduped, with count (no truncation)
            if imports:
                normalized = {self._short_import(imp) for imp in imports}
                uniq_imports = sorted(i for i in normalized if i)
                total_imports = len(uniq_imports)
                if uniq_imports:
                    lines.append(f"- **imports ({total_imports}):** " + ", ".join(uniq_imports))
                else:
                    lines.append("- **imports (0):** _none_")
            else:
                lines.append("- **imports (0):** _none_")

            # Calls: names only, deduped, hide very common/builtin names, with count (no truncation)
            if calls:
                names = []
                for c in calls:
                    if isinstance(c, dict):
                        n = c.get('name', '')
                    else:
                        n = str(c)
                    if n:
                        names.append(n)
                uniq_calls = sorted(set(names))
                total_calls = len(uniq_calls)

                # Filter out a conservative set of very common/builtin-ish call names
                common_builtins = {
                    'len', 'range', 'enumerate', 'print', 'str', 'int', 'float', 'bool',
                    'list', 'dict', 'set', 'sorted', 'min', 'max', 'sum', 'map', 'filter',
                    'open', 'close', 'read', 'write', 'strip', 'split', 'format', 'append',
                }

                def _is_common_call(name: str) -> bool:
                    # For dotted names, look at the last segment (e.g. obj.append -> append)
                    last = name.split('.')[-1]
                    return last in common_builtins

                interesting_calls = [n for n in uniq_calls if not _is_common_call(n)]

                if interesting_calls:
                    lines.append(f"- **calls ({total_calls}):** " + ", ".join(interesting_calls))
                else:
                    # No interesting calls to show, but still expose the total count
                    lines.append(f"- **calls ({total_calls}):** _common/builtin only_")
            else:
                lines.append("- **calls (0):** _none_")

            lines.append("")

        return "\n".join(lines)

    def _format_defs_brief(self, defs: List[Dict[str, Any]]) -> str:
        """Return a compact summary of definitions: short_type name (Lline)."""
        items = []

        # Names that are not useful to show (destructuring patterns, anonymous)
        skip_names = {'{', '[', '?', '', '=>', 'function', '{'}

        def visit(def_list: List[Dict[str, Any]], depth: int = 0):
            for d in def_list:
                if len(items) >= 8:
                    return
                sig = d.get('signature', '')
                line = d.get('line', None)
                raw_type = d.get('type', 'def')
                def_type = self._short_def_type(raw_type)

                # Heuristic to get a short name from the signature
                name = self._infer_name_from_signature(sig)

                # Skip unhelpful definitions (destructuring, anonymous)
                if name in skip_names or name.startswith('{') or name.startswith('['):
                    # Still recurse into children which may have useful names
                    children = d.get('children') or []
                    if children and depth < 1:
                        visit(children, depth + 1)
                    continue

                if line is not None:
                    items.append(f"{def_type} {name} (L{line})")
                else:
                    items.append(f"{def_type} {name}")

                # Recurse into children for a small number of nested defs
                children = d.get('children') or []
                if children and depth < 1:  # only one level deep
                    visit(children, depth + 1)

        visit(defs)

        if not items:
            return "_none_"

        return ", ".join(items)

    def _infer_name_from_signature(self, sig: str) -> str:
        """Best-effort extraction of an identifier from a signature string."""
        if not sig:
            return "?"
        # Only look at first line to avoid long bodies
        first = sig.split("\n", 1)[0].strip()
        # Split on '(' to drop parameters
        before_paren = first.split('(', 1)[0]
        tokens = before_paren.strip().split()
        if not tokens:
            return "?"
        # Last token is usually the name
        return tokens[-1]

    def _short_def_type(self, raw_type: str) -> str:
        """Map verbose Tree-sitter node types to short, readable labels.

        Examples:
        - expression_statement -> Expr.
        - function_definition  -> func_def
        """
        if not raw_type:
            return "def"

        mapping = {
            "expression_statement": "Expr.",
            "function_definition": "func_def",
        }

        if raw_type in mapping:
            return mapping[raw_type]

        # Generic fallbacks for families of types
        if "class" in raw_type:
            return "class"
        if "function" in raw_type:
            return "func"
        if "method" in raw_type:
            return "method"

        return raw_type

    def _short_import(self, imp: str) -> str:
        """Normalize verbose import statements to compact forms for the index.

        Examples:
        - "from .config import MapperConfig" -> "config.MapperConfig"
        - "from foo.bar import Baz"         -> "foo.bar.Baz"
        - "import foo.bar as fb"            -> "foo.bar"
        - "import java.util.List;"          -> "java.util.List"
        - "using System.Text;"              -> "System.Text"
        - "#include <vector>"               -> "vector"
        - "import { Foo } from 'mod'"       -> "mod.Foo"
        """
        if not imp:
            return ""

        # Collapse multi-line imports to single line and normalize whitespace
        text = ' '.join(imp.split()).strip()

        try:
            # Python-style: from X import Y
            if text.startswith("from ") and " import " in text:
                # from X import Y, Z
                _, rest = text.split("from ", 1)
                module_part, names_part = rest.split(" import ", 1)
                module = module_part.strip().lstrip(".")  # drop leading relative dots
                first_name = names_part.split(",")[0].strip().split(" as ")[0].strip()
                if module and first_name:
                    return f"{module}.{first_name}"
                return module or first_name

            # Python-style: import X, Y as Z
            if text.startswith("import "):
                names_part = text[len("import ") :]
                first_name = names_part.split(",")[0].strip().split(" as ")[0].strip()
                # Drop trailing semicolon if present (Java/JS)
                if first_name.endswith(";"):
                    first_name = first_name[:-1].rstrip()
                return first_name

            # C# "using" directive
            if text.startswith("using "):
                names_part = text[len("using ") :]
                # Remove trailing semicolon
                names_part = names_part.rstrip(";").strip()
                return names_part

            # C/C++ preprocessor include: #include <vector> or #include "foo.h"
            if text.startswith("#include"):
                # Extract the header name between < > or " "
                remainder = text[len("#include") :].strip()
                if remainder.startswith("<") and ">" in remainder:
                    header = remainder[1 : remainder.find(">")]
                elif remainder.startswith('"') and '"' in remainder[1:]:
                    header = remainder[1 : remainder.find('"', 1)]
                else:
                    header = remainder
                return header

            # JavaScript/TypeScript style: import { Foo } from 'mod'; or import Foo from 'mod';
            if text.startswith("import ") and " from " in text:
                # Strip trailing semicolon
                no_semi = text.rstrip(";")
                _, rest = no_semi.split("import ", 1)
                parts = rest.split(" from ", 1)
                if len(parts) != 2:
                    return text  # Malformed, return as-is
                bindings_part, module_part = parts
                # module_part is typically a quoted string
                module_part = module_part.strip()
                # Remove surrounding quotes
                if (module_part.startswith("'") and module_part.endswith("'")) or (
                    module_part.startswith('"') and module_part.endswith('"')
                ):
                    module = module_part[1:-1]
                else:
                    module = module_part

                bindings_part = bindings_part.strip()
                # Named import: { Foo, Bar } or { Foo } or incomplete { Foo, Bar
                if bindings_part.startswith("{"):
                    # Strip braces if present
                    inner = bindings_part.lstrip("{").rstrip("}")
                    first_name = inner.split(",")[0].strip().split(" as ")[0].strip()
                elif bindings_part.startswith("*"):
                    # Namespace import: * as foo
                    first_name = bindings_part.split(" as ")[-1].strip() if " as " in bindings_part else "*"
                else:
                    # Default import
                    first_name = bindings_part.split(",")[0].strip().split(" as ")[0].strip()

                if module and first_name:
                    return f"{module}.{first_name}"
                return module or first_name
        except Exception:
            # Fall back to raw text if parsing fails
            return text

        # Default: return original for non-Python or unrecognized forms
        return text
class MarkdownFormatter(Formatter):
    """Markdown output formatter"""
    
    def format(self, results: Dict[str, Any]) -> str:
        lines = ["# Code Map", ""]
        
        lines.append(f"**Total files:** {results['total_files']}")
        lines.append("")
        
        for file_info in results['files']:
            lines.append(f"## {file_info['path']}")
            lines.append("")
            lines.append(f"- **Language:** {file_info['language']}")
            lines.append(f"- **Size:** {file_info['size']} bytes")
            lines.append("")
            
            definitions = file_info['map']['definitions']
            if definitions:
                # Pass file path for context in definitions
                file_name = file_info['path'].split('\\')[-1].split('/')[-1]  # Just filename
                lines.extend(self._format_definitions(definitions, level=3, file_path=file_name))
            else:
                lines.append("*No definitions found*")
                lines.append("")
            lines.append("")  # Blank line between files
        
        return "\n".join(lines)
    
    def _format_definitions(self, definitions: List[Dict], level: int = 3, file_path: str = "") -> List[str]:
        """Format definitions recursively as markdown"""
        lines = []
        
        for defn in definitions:
            # Format signature
            sig = defn['signature'].replace('\n', ' ').strip()
            
            # Format line range
            line_info = f"Lines {defn['line']}-{defn['end_line']}" if defn.get('end_line', 0) > defn['line'] else f"Line {defn['line']}"
            
            # Create heading with file context for easier navigation
            heading = "#" * level
            if file_path and level == 3:  # Top-level definitions only
                lines.append(f"{heading} {defn['type']}: `{sig}` *({line_info} in {file_path})*")
            else:
                lines.append(f"{heading} {defn['type']}: `{sig}` *({line_info})*")
            
            # Format comments if present (more compact)
            if 'comments' in defn and defn['comments']:
                lines.append("")
                lines.append("**Comments:**")
                for comment in defn['comments']:
                    lines.append(f"> {comment}")
            
            lines.append("")  # Single blank line after each definition
            
            # Recurse into children
            if 'children' in defn and defn['children']:
                lines.extend(self._format_definitions(defn['children'], level + 1, file_path))
        
        return lines


class TreeFormatter(Formatter):
    """Tree-sitter AST output formatter - shows full parse tree"""
    
    def format(self, results: Dict[str, Any]) -> str:
        lines = []
        
        for file_info in results['files']:
            lines.append(f"\n{'='*80}")
            lines.append(f"File: {file_info['path']}")
            lines.append(f"Language: {file_info['language']}")
            lines.append(f"Size: {file_info['size']} bytes")
            lines.append('='*80)
            lines.append("")
            
            # Show full AST if available (it's inside the 'map' dict)
            if 'ast' in file_info.get('map', {}):
                lines.append(file_info['map']['ast'])
            else:
                lines.append("(AST not available - tree format requires parser support)")
            
            lines.append("")
        
        return "\n".join(lines)


class ImpactFormatter(Formatter):
    """Impact analysis formatter - shows dependencies and calls for impact analysis"""
    
    def format(self, results: Dict[str, Any]) -> str:
        lines = ["# Impact Analysis Report", ""]
        
        # Build reverse dependency map
        file_imports = {}  # file -> imports
        reverse_deps = {}  # file -> files that import it
        
        for file_info in results['files']:
            path = file_info['path']
            imports = file_info.get('map', {}).get('imports', [])
            file_imports[path] = imports
            
            # Parse imports to find referenced files (simplified)
            for imp in imports:
                # Extract module names from import statements
                if 'from' in imp and 'import' in imp:
                    module = imp.split('from')[1].split('import')[0].strip()
                elif 'import' in imp:
                    module = imp.split('import')[1].split('as')[0].strip().split(',')[0].strip()
                else:
                    continue
                
                if module not in reverse_deps:
                    reverse_deps[module] = []
                reverse_deps[module].append(path)
        
        # Format output
        for file_info in results['files']:
            lines.append(f"\n{'='*80}")
            lines.append(f"## File: {file_info['path']}")
            lines.append('='*80)
            lines.append("")
            
            # Imports (dependencies)
            imports = file_info.get('map', {}).get('imports', [])
            if imports:
                lines.append("### Dependencies (imports):")
                for imp in imports:
                    lines.append(f"  - {imp}")
                lines.append("")
            
            # Function/method calls
            calls = file_info.get('map', {}).get('calls', [])
            if calls:
                lines.append(f"### Functions Called ({len(calls)}):")
                for call in calls[:20]:  # Limit to first 20
                    # Support both legacy string entries and new dict records
                    if isinstance(call, dict):
                        name = call.get('name', '')
                        line = call.get('line')
                        if line is not None:
                            lines.append(f"  - {name} (line {line})")
                        else:
                            lines.append(f"  - {name}")
                    else:
                        lines.append(f"  - {call}")
                if len(calls) > 20:
                    lines.append(f"  ... and {len(calls) - 20} more")
                lines.append("")
            
            # Definitions
            definitions = file_info.get('map', {}).get('definitions', [])
            if definitions:
                lines.append(f"### Exports (definitions) [{len(definitions)}]:")
                for defn in definitions[:10]:
                    sig = defn['signature'].replace('\n', ' ').strip()
                    if len(sig) > 80:
                        sig = sig[:77] + "..."
                    lines.append(f"  - {defn['type']}: {sig} (line {defn['line']})")
                if len(definitions) > 10:
                    lines.append(f"  ... and {len(definitions) - 10} more")
                lines.append("")
            
            # Reverse dependencies (who imports this file)
            path_parts = file_info['path'].split('/')
            module_name = path_parts[-1].replace('.py', '').replace('.js', '').replace('.go', '')
            if module_name in reverse_deps:
                lines.append(f"### Impact: Files that import '{module_name}':")
                for dep in reverse_deps[module_name]:
                    lines.append(f"  - {dep}")
                lines.append("")
        
        lines.append(f"\n**Total files analyzed:** {results['total_files']}")
        return "\n".join(lines)
