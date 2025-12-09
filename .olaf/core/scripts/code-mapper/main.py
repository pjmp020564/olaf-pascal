#!/usr/bin/env python3
"""
Code Mapper CLI - Extract code structure maps using tree-sitter

Usage:
    code_mapper [OPTIONS] [PATHS...]

Examples:
    code_mapper .                          # Map current directory
    code_mapper src/ lib/                  # Map specific directories
    code_mapper . -o output.json           # Save to JSON file
    code_mapper . --format markdown        # Output as markdown
    code_mapper . --max-depth 3            # Limit recursion depth
"""

import argparse
import sys
import json
from pathlib import Path
from typing import List, Optional

# Handle both package and standalone execution
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    import mapper
    import formatters
    import config
    import contextual_read
    import impact_query
    import foundation
    CodeMapper = mapper.CodeMapper
    JSONFormatter = formatters.JSONFormatter
    TextFormatter = formatters.TextFormatter
    MarkdownFormatter = formatters.MarkdownFormatter
    TreeFormatter = formatters.TreeFormatter
    ImpactFormatter = formatters.ImpactFormatter
    IndexMarkdownFormatter = formatters.IndexMarkdownFormatter
    MapperConfig = config.MapperConfig
else:
    # Running as Python script
    try:
        from .mapper import CodeMapper
        from .formatters import JSONFormatter, TextFormatter, MarkdownFormatter, TreeFormatter, ImpactFormatter, IndexMarkdownFormatter
        from .config import MapperConfig
    except ImportError:
        # Allow running as a script
        from mapper import CodeMapper
        from formatters import JSONFormatter, TextFormatter, MarkdownFormatter, TreeFormatter, ImpactFormatter
        from config import MapperConfig


def main():
    parser = argparse.ArgumentParser(
        description="Extract code structure maps using tree-sitter",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument(
        "paths",
        nargs="*",
        default=["."],
        help="Paths to map (files or directories)"
    )
    
    parser.add_argument(
        "-o", "--output",
        type=str,
        help="Output file (default: stdout)"
    )
    
    parser.add_argument(
        "-f", "--format",
        choices=["json", "text", "markdown", "tree", "impact", "md-index"],
        default="text",
        help=(
            "Output format (default: text). 'tree' shows full AST, 'impact' shows dependencies, "
            "'md-index' is a concise Markdown index for repo discovery"
        ),
    )
    parser.add_argument(
        "--max-depth",
        type=int,
        help="Maximum directory recursion depth"
    )
    
    parser.add_argument(
        "--max-file-size",
        type=int,
        default=1024 * 1024,  # 1MB
        help="Maximum file size to process in bytes (default: 1MB)"
    )
    
    parser.add_argument(
        "--ignore-file",
        type=str,
        default=".gitignore",
        help="Ignore file to respect (default: .gitignore)"
    )
    
    parser.add_argument(
        "--no-gitignore",
        action="store_true",
        help="Don't respect .gitignore files"
    )
    
    parser.add_argument(
        "--include-comments",
        action="store_true",
        help="Include comments in output (increases token count)"
    )
    
    parser.add_argument(
        "--languages",
        type=str,
        help="Comma-separated list of languages to process (e.g., 'python,javascript')"
    )
    
    parser.add_argument(
        "--parallel",
        type=int,
        default=4,
        help="Number of parallel workers (default: 4)"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )
    
    parser.add_argument(
        "--impact-query",
        type=str,
        metavar="FILE:SYMBOL",
        help="Query impact of modifying a symbol (e.g., 'file.py:MyClass' or 'file.py:my_function')"
    )
    
    parser.add_argument(
        "--contextual-read",
        type=str,
        metavar="FILE:SYMBOL_OR_LINES",
        help="Read code with full context (e.g., 'file.py:MyClass' or 'file.py:100-150')"
    )
    
    parser.add_argument(
        "--show-related-code",
        action="store_true",
        help="Show code snippets from related files (use with --contextual-read)"
    )
    
    parser.add_argument(
        "--show-all-calls",
        action="store_true",
        help="Show all function calls including standard library (default: hide stdlib)"
    )
    
    parser.add_argument(
        "--foundation",
        type=str,
        metavar="PATH",
        help="Generate foundation files (PROJECT_STRUCTURE.md, CODE_MAP.md, STRUCTURAL_FILES.md) for the project"
    )
    parser.add_argument(
        "--foundation-lite",
        type=str,
        metavar="PATH",
        help=(
            "Generate a lightweight foundation (PROJECT_STRUCTURE.md, CODE_INDEX.md, STRUCTURAL_FILES.md) "
            "without CODE_MAP.md for faster overview runs"
        ),
    )
    
    parser.add_argument(
        "--test-coverage",
        nargs="*",
        metavar="PATH",
        help="Analyze test coverage for paths (finds untested code, default: current directory)"
    )
    
    parser.add_argument(
        "--language",
        type=str,
        metavar="LANG",
        help="Filter to specific language for test coverage analysis"
    )
    
    parser.add_argument(
        "--output-dir",
        type=str,
        metavar="DIR",
        help="Output directory for generated files (default: same as analyzed path)"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0"
    )
    
    args = parser.parse_args()
    
    # Handle foundation generation modes (full and lite)
    if args.foundation or args.foundation_lite:
        from foundation import run_foundation_generator
        # Prefer explicit foundation-lite path if provided, otherwise use foundation path or default '.'
        if args.foundation_lite and not args.foundation:
            args.foundation = args.foundation_lite
        if not args.foundation:
            args.foundation = "."
        return run_foundation_generator(args)
    
    # Handle test coverage analysis mode
    if args.test_coverage is not None:
        from test_coverage import run_test_coverage_analyzer
        # Convert empty list to ['.'] for current directory
        if not args.test_coverage:
            args.paths = ['.']
        else:
            args.paths = args.test_coverage
        return run_test_coverage_analyzer(args)
    
    # Handle contextual read mode
    if args.contextual_read:
        from contextual_read import run_contextual_read
        return run_contextual_read(args)
    
    # Handle impact query mode
    if args.impact_query:
        from impact_query import run_impact_query
        return run_impact_query(args)
    
    # Build config
    config = MapperConfig(
        max_depth=args.max_depth,
        max_file_size=args.max_file_size,
        respect_gitignore=not args.no_gitignore,
        ignore_file=args.ignore_file if not args.no_gitignore else None,
        include_comments=args.include_comments,
        include_ast=(args.format == "tree"),  # Enable AST for tree format
        languages=args.languages.split(",") if args.languages else None,
        parallel_workers=args.parallel,
        verbose=args.verbose
    )
    
    # Create mapper
    mapper = CodeMapper(config)
    
    # Process paths
    try:
        results = mapper.map_paths(args.paths)
        
        # Format output
        if args.format == "json":
            formatter = JSONFormatter()
        elif args.format == "markdown":
            formatter = MarkdownFormatter()
        elif args.format == "tree":
            formatter = TreeFormatter()
        elif args.format == "impact":
            formatter = ImpactFormatter()
        elif args.format == "md-index":
            formatter = IndexMarkdownFormatter()
        else:
            formatter = TextFormatter()
        
        output = formatter.format(results)
        
        # Write output
        if args.output:
            Path(args.output).write_text(output, encoding="utf-8")
            if args.verbose:
                print(f"Output written to {args.output}", file=sys.stderr)
        else:
            # Ensure UTF-8 output on Windows
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
            print(output)
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
