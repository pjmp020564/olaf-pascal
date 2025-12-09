#!/usr/bin/env python3
"""
Find methods/functions with many parameters using Tree-sitter.

This is a pure Tree-sitter tool (no LSP). It scans a codebase and lists
all functions/methods that have more than a threshold number of parameters.

Usage:
    python find_methods_with_many_params.py <workspace_path> [--min-params N] [--output FILE]

Examples:
    python find_methods_with_many_params.py ./src
    python find_methods_with_many_params.py ./src --min-params 5
    python find_methods_with_many_params.py ./src --min-params 4 --output results.txt
"""

import argparse
import sys
from pathlib import Path
from collections import defaultdict

from mapper import CodeMapper
from config import MapperConfig


def find_methods_with_many_params(workspace_path: str, min_params: int = 4, languages: list = None):
    """
    Find methods/functions with N+ parameters using Tree-sitter.
    
    Args:
        workspace_path: Directory to scan
        min_params: Minimum parameter count to report (default: 4)
        languages: Optional list of languages to filter (default: all)
    
    Returns:
        List of candidate dicts with file, line, name, params, signature, class
    """
    config = MapperConfig(max_depth=10, languages=languages)
    mapper = CodeMapper(config)
    
    results = mapper.map_paths([workspace_path])
    
    candidates = []
    
    for file_info in results['files']:
        definitions = file_info.get('map', {}).get('definitions', [])
        
        def check_params(defs, parent_class=None):
            for defn in defs:
                # Match function/method definitions across languages
                if defn['type'] in (
                    'function_definition', 'method_definition', 'method_declaration',
                    'function_declaration', 'function_item',  # Rust
                    'method', 'constructor_declaration'
                ):
                    sig = defn['signature']
                    if '(' in sig and ')' in sig:
                        param_section = sig.split('(')[1].split(')')[0]
                        # Count parameters (commas + 1, unless empty)
                        param_count = param_section.count(',') + 1 if param_section.strip() else 0
                        
                        if param_count >= min_params:
                            # Extract method/function name
                            name_part = sig.split('(')[0]
                            method_name = name_part.split()[-1] if name_part.split() else '?'
                            
                            candidates.append({
                                'file': file_info['path'],
                                'language': file_info['language'],
                                'line': defn['line'],
                                'name': method_name,
                                'params': param_count,
                                'signature': sig.split('\n')[0][:120],
                                'class': parent_class
                            })
                
                # Recurse into class children
                if defn['type'] in ('class_declaration', 'class_definition', 'impl_item'):
                    class_name = None
                    sig_parts = defn['signature'].split()
                    if len(sig_parts) > 1:
                        class_name = sig_parts[1].split('<')[0].split('(')[0]
                    if 'children' in defn:
                        check_params(defn['children'], class_name)
        
        check_params(definitions)
    
    return candidates


def format_output(candidates, workspace_path: str) -> str:
    """
    Format candidates grouped by file, sorted alphabetically.
    
    Returns a string with indented output.
    """
    if not candidates:
        return "No methods/functions found with the specified parameter threshold.\n"
    
    # Group by file
    by_file = defaultdict(list)
    for c in candidates:
        by_file[c['file']].append(c)
    
    lines = []
    lines.append(f"Methods/functions with many parameters")
    lines.append(f"Workspace: {workspace_path}")
    lines.append(f"Total found: {len(candidates)}")
    lines.append("=" * 70)
    lines.append("")
    
    workspace = Path(workspace_path).resolve()
    
    for file_path in sorted(by_file.keys()):
        file_candidates = sorted(by_file[file_path], key=lambda x: x['line'])
        
        # Try to show relative path
        try:
            rel_path = Path(file_path).relative_to(workspace)
        except ValueError:
            rel_path = Path(file_path).name
        
        lines.append(f"{rel_path}")
        
        for c in file_candidates:
            class_info = f" ({c['class']})" if c['class'] else ""
            lines.append(f"    Line {c['line']:4d}: {c['name']}() - {c['params']} params{class_info}")
            lines.append(f"             {c['signature']}...")
        
        lines.append("")
    
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Find methods/functions with many parameters using Tree-sitter."
    )
    parser.add_argument(
        "workspace",
        help="Path to the directory to analyze"
    )
    parser.add_argument(
        "--min-params", "-m",
        type=int,
        default=4,
        help="Minimum number of parameters to report (default: 4)"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Optional output file path (default: print to console)"
    )
    parser.add_argument(
        "--languages", "-l",
        type=str,
        default=None,
        help="Comma-separated list of languages to include (default: all)"
    )
    
    args = parser.parse_args()
    
    workspace = Path(args.workspace).resolve()
    if not workspace.exists():
        print(f"Error: Workspace path does not exist: {workspace}", file=sys.stderr)
        return 1
    
    languages = None
    if args.languages:
        languages = [lang.strip() for lang in args.languages.split(',')]
    
    print(f"Analyzing {workspace}...", file=sys.stderr)
    candidates = find_methods_with_many_params(str(workspace), args.min_params, languages)
    
    output = format_output(candidates, str(workspace))
    
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(output, encoding='utf-8')
        print(f"Results written to: {output_path}", file=sys.stderr)
    else:
        print(output)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
