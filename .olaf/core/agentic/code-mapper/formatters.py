"""
Output formatters for different formats
"""

import json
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
            
            # Function calls
            calls = file_info.get('map', {}).get('calls', [])
            if calls:
                lines.append(f"### Functions Called ({len(calls)}):")
                for call in calls[:20]:  # Limit to first 20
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
