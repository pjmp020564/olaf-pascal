"""
Impact query tool - analyze what would be affected by modifying a specific symbol
"""

import sys
from pathlib import Path
from typing import List, Dict, Any, Set, Optional

try:
    from .mapper import CodeMapper
    from .config import MapperConfig
    from .contextual_read import is_standard_library_call
except ImportError:
    from mapper import CodeMapper
    from config import MapperConfig
    from contextual_read import is_standard_library_call


# Standard library import patterns by language
STDLIB_IMPORT_PATTERNS = {
    'go': [
        'fmt', 'os', 'io', 'net', 'time', 'strings', 'encoding', 'errors', 
        'context', 'sync', 'log', 'bytes', 'path', 'unicode', 'bufio', 'flag',
        'hash', 'html', 'image', 'math', 'mime', 'plugin', 'reflect', 'regexp',
        'runtime', 'sort', 'strconv', 'testing', 'text', 'unsafe', 'archive',
        'compress', 'container', 'crypto', 'database', 'debug', 'embed', 'expvar',
        'go/', 'index', 'internal'
    ],
    'python': [
        'os', 'sys', 'json', 're', 'time', 'datetime', 'logging', 'pathlib',
        'typing', 'collections', 'itertools', 'functools', 'operator', 'io',
        'csv', 'math', 'random', 'string', 'subprocess', 'threading', 'multiprocessing',
        'asyncio', 'unittest', 'pytest', 'abc', 'contextlib', 'copy', 'pickle',
        'shelve', 'sqlite3', 'argparse', 'configparser', 'email', 'http', 'urllib',
        'xml', 'html', 'socket', 'ssl', 'select', 'struct', 'codecs', 'locale'
    ],
    'java': [
        'java.lang', 'java.util', 'java.io', 'java.nio', 'java.net', 'java.time',
        'java.text', 'java.math', 'java.security', 'java.sql', 'javax.sql',
        'java.beans', 'java.awt', 'javax.swing', 'java.applet', 'javax.crypto',
        'java.rmi', 'javax.naming', 'javax.xml', 'org.xml', 'org.w3c.dom'
    ],
    'javascript': [
        'fs', 'path', 'http', 'https', 'url', 'util', 'events', 'stream',
        'buffer', 'crypto', 'os', 'child_process', 'cluster', 'dns', 'net',
        'readline', 'repl', 'tty', 'zlib', 'assert', 'console', 'process'
    ],
    'typescript': [
        'fs', 'path', 'http', 'https', 'url', 'util', 'events', 'stream',
        'buffer', 'crypto', 'os', 'child_process', 'cluster', 'dns', 'net',
        'readline', 'repl', 'tty', 'zlib', 'assert', 'console', 'process'
    ],
}

# Common third-party libraries to exclude (not project code)
THIRD_PARTY_PATTERNS = [
    'github.com/fatih', 'github.com/shopspring', 'github.com/pkoukk',
    'github.com/spf13', 'github.com/pkg', 'gopkg.in',  # Go common libs
    'numpy', 'pandas', 'requests', 'flask', 'django',  # Python common libs
    'react', 'vue', 'angular', 'lodash', 'axios',  # JS/TS common libs
    'org.springframework', 'org.apache', 'com.google',  # Java common libs
]


def is_standard_library_import(imp: str, language: str) -> bool:
    """Check if an import is from standard library or common third-party"""
    patterns = STDLIB_IMPORT_PATTERNS.get(language, [])
    
    # Clean the import string - extract just the module name
    clean_imp = imp.strip().strip('"').strip("'")
    
    # For Python, handle "import X" and "from X import Y"
    if language == 'python':
        if clean_imp.startswith('import '):
            clean_imp = clean_imp.replace('import ', '').split()[0]
        elif clean_imp.startswith('from '):
            clean_imp = clean_imp.replace('from ', '').split()[0]
    
    # Check stdlib patterns
    for pattern in patterns:
        if clean_imp == pattern or clean_imp.startswith(f"{pattern}/") or clean_imp.startswith(f"{pattern}."):
            return True
    
    # Check third-party patterns
    for pattern in THIRD_PARTY_PATTERNS:
        if pattern in clean_imp:
            return True
    
    return False


def find_symbol_in_file(file_info: Dict[str, Any], symbol_name: str) -> Optional[Dict]:
    """Find a symbol (function/class) in a file's definitions"""
    
    def search_definitions(definitions: List[Dict], path: str = "") -> Optional[Dict]:
        for defn in definitions:
            sig = defn['signature']
            # Extract name from signature - handle multiple language patterns
            if symbol_name in sig:
                # More precise check - look for actual symbol name with language-specific keywords
                # Python: class/def, JavaScript/TypeScript: class/function, Go: func/type, etc.
                patterns = [
                    f"class {symbol_name}",      # Python, JS, TS, Java
                    f"def {symbol_name}",        # Python
                    f"function {symbol_name}",   # JavaScript
                    f"func {symbol_name}",       # Go
                    f"type {symbol_name}",       # Go, TypeScript
                    f"interface {symbol_name}",  # Go, TypeScript, Java
                    f"struct {symbol_name}",     # Go, C
                    f"{symbol_name}(",           # Generic function call pattern
                    f"{symbol_name}:",           # Python class with colon
                    f"fn {symbol_name}",         # Rust
                    f"pub fn {symbol_name}",     # Rust public
                    f"async fn {symbol_name}",   # Rust async
                ]
                
                if any(pattern in sig for pattern in patterns):
                    return {
                        'type': defn['type'],
                        'signature': defn['signature'],
                        'line': defn['line'],
                        'path': path
                    }
            
            # Search in children
            if 'children' in defn and defn['children']:
                child_path = f"{path}.{symbol_name}" if path else symbol_name
                result = search_definitions(defn['children'], child_path)
                if result:
                    return result
        return None
    
    definitions = file_info.get('map', {}).get('definitions', [])
    return search_definitions(definitions)


def find_callers(results: Dict[str, Any], symbol_name: str, target_file: str) -> List[Dict]:
    """Find all files that call the given symbol"""
    callers = []
    
    # Also search for fully qualified calls (e.g., package.Symbol)
    target_path = Path(target_file)
    # Extract possible package/module names
    possible_patterns = [
        symbol_name,  # Direct call: TellPlan
        f".{symbol_name}",  # Method call: something.TellPlan
    ]
    
    # Add package-qualified versions if we can determine package name
    if target_path.exists():
        # For Go: parent directory name is often the package name
        package_name = target_path.parent.name
        possible_patterns.append(f"{package_name}.{symbol_name}")  # plan_exec.TellPlan
    
    for file_info in results['files']:
        calls = file_info.get('map', {}).get('calls', [])
        
        # Check if this file calls the symbol (with any of the possible names)
        found_call = None
        for call in calls:
            # Try each pattern
            for pattern in possible_patterns:
                if pattern in call:
                    # More specific checks to avoid false positives, especially for Java where
                    # field names like "theFQContainer" would otherwise match "FQContainer".

                    # 1) Exact match: "foo" (very rare, but keep for non-Java languages)
                    if call == pattern:
                        found_call = call
                        break

                    # 2) Direct call: "foo(" or "pkg.foo("
                    if call == f"{pattern}(" or call.startswith(f"{pattern}("):
                        found_call = call
                        break

                    # 3) Method-style call: "something.foo(" or "something.pkg.foo("
                    if f".{symbol_name}(" in call:
                        found_call = call
                        break
            if found_call:
                break
        
        if found_call:
            callers.append({
                'file': file_info['path'],
                'language': file_info['language'],
                'call': found_call
            })
    
    return callers


def find_importers(results: Dict[str, Any], target_file: str) -> List[Dict]:
    """Find files that import the target file"""
    importers = []
    
    # Extract module name from file path
    target_path = Path(target_file)
    module_name = target_path.stem  # filename without extension
    
    for file_info in results['files']:
        if file_info['path'] == target_file:
            continue
            
        imports = file_info.get('map', {}).get('imports', [])
        
        for imp in imports:
            # Check if this import references the target file
            if module_name in imp:
                importers.append({
                    'file': file_info['path'],
                    'language': file_info['language'],
                    'import': imp
                })
                break  # Only count each file once
    
    return importers


def find_symbol_in_definitions(definitions: List[Dict], symbol_name: str, parent_class: str = None) -> List[Dict]:
    """Recursively find all definitions of a symbol"""
    found = []
    
    for defn in definitions:
        sig = defn['signature']
        
        # Check if this definition matches - support multiple language patterns
        if symbol_name in sig:
            patterns = [
                f"class {symbol_name}",      # Python, JS, TS, Java
                f"def {symbol_name}",        # Python
                f"function {symbol_name}",   # JavaScript
                f"func {symbol_name}",       # Go
                f"type {symbol_name}",       # Go, TypeScript
                f"interface {symbol_name}",  # Go, TypeScript, Java
                f"fn {symbol_name}",         # Rust
                f"pub fn {symbol_name}",     # Rust public
            ]
            
            if any(pattern in sig for pattern in patterns):
                found.append({
                    'type': defn['type'],
                    'signature': sig.split('\n')[0][:80],  # First line only
                    'line': defn['line'],
                    'parent': parent_class
                })
        
        # If this is a class, search its methods
        if defn['type'] in ('class_definition', 'class_declaration'):
            class_name = sig.split()[1].split('(')[0].split(':')[0]
            if 'children' in defn:
                found.extend(find_symbol_in_definitions(defn['children'], symbol_name, class_name))
    
    return found


def find_enhanced_callers(results: Dict, symbol_name: str, target_file: str, target_file_info: Dict) -> List[Dict]:
    """
    Enhanced caller detection using pattern matching for polymorphic calls.
    Searches for:
    - Direct calls: symbol_name()
    - Method calls through parent types/interfaces
    - Abstract method implementations
    """
    callers = []
    language = target_file_info.get('language', 'unknown')
    
    # Check if this is a method in a class
    parent_class = None
    abstract_parent = None
    
    # Search for parent class/interface in the symbol's signature
    sig = target_file_info.get('map', {}).get('definitions', [])
    for defn in sig:
        if 'children' in defn and defn['type'] in ('class_declaration', 'class_definition'):
            # Check if our symbol is a child of this class
            for child in defn['children']:
                if symbol_name in child.get('signature', ''):
                    parent_class = defn['signature'].split()[1].split('(')[0].split('<')[0]
                    # Check if it extends/implements something
                    if 'extends' in defn['signature'] or 'implements' in defn['signature']:
                        parts = defn['signature'].split()
                        for i, part in enumerate(parts):
                            if part in ('extends', 'implements') and i + 1 < len(parts):
                                abstract_parent = parts[i + 1].strip('<').strip(',').strip()
                    break
    
    # Search patterns
    patterns = [
        f"{symbol_name}(",           # Direct call
        f".{symbol_name}(",          # Method call
    ]
    
    # Add parent class patterns if found
    if parent_class:
        patterns.extend([
            f"new {parent_class}(",  # Instantiation
            f": {parent_class}",      # Type annotation
            f"<{parent_class}>",      # Generics
        ])
    
    if abstract_parent:
        patterns.extend([
            f"new {abstract_parent}(",
            f": {abstract_parent}",
            f"<{abstract_parent}>",
        ])
    
    # Search all files
    for file_info in results['files']:
        file_path = file_info['path']
        if file_path == target_file:
            continue  # Skip self-references
        
        calls = file_info.get('map', {}).get('calls', [])
        
        # Check calls for pattern matches
        for call in calls:
            for pattern in patterns:
                if pattern in call:
                    callers.append({
                        'file': file_path,
                        'language': file_info['language'],
                        'call': call,
                        'pattern': 'enhanced'
                    })
                    break  # Only count once per file
    
    return callers


def run_impact_query(args) -> int:
    """Run impact analysis query for a specific symbol"""
    
    # Parse the query: FILE:SYMBOL
    if ':' not in args.impact_query:
        print("Error: Impact query must be in format FILE:SYMBOL", file=sys.stderr)
        print("Example: python run.py --impact-query 'mapper.py:CodeMapper'", file=sys.stderr)
        return 1
    
    target_file, symbol_name = args.impact_query.split(':', 1)
    
    # Resolve file path
    target_path = Path(target_file).resolve()
    if not target_path.exists():
        print(f"Error: File not found: {target_file}", file=sys.stderr)
        return 1
    
    # Determine search paths
    project_root = None
    # Note: args.paths defaults to ["."] so we need to check if it's the default
    if args.paths and args.paths != ["."]:
        # User explicitly provided paths
        search_paths = args.paths
    else:
        # Auto-detect project root and search from appropriate package level
        project_root = target_path.parent
        # Try to find project root by looking for common markers
        for _ in range(3):
            if (project_root / '.git').exists() or \
               (project_root / 'go.mod').exists() or \
               (project_root / 'package.json').exists() or \
               (project_root / 'pyproject.toml').exists() or \
               (project_root / 'Cargo.toml').exists():
                break
            if project_root.parent == project_root:  # Reached filesystem root
                break
            project_root = project_root.parent
        
        print(f"[FOUND PROJECT ROOT: {project_root}]", file=sys.stderr)
        sys.stderr.flush()
        
        # For cross-package discovery, search the entire package tree
        # If file is deep (e.g., app/cli/plan_exec/tell.go), search from
        # the package root (e.g., app/cli) not just the immediate directory
        try:
            parts = target_path.relative_to(project_root).parts
            if len(parts) >= 3:  # Deep structure like app/cli/plan_exec/file.go
                # Search from package root level (e.g., app/cli)
                package_root = project_root / parts[0] / parts[1]
                if package_root.exists():
                    search_paths = [str(package_root)]
                else:
                    search_paths = [str(project_root)]
            else:
                search_paths = [str(project_root)]
        except ValueError:
            # target_path is not relative to project_root
            search_paths = [str(project_root)]
    
    # Always ensure the target file is included
    if str(target_path) not in search_paths and str(target_path.parent) not in search_paths:
        search_paths.append(str(target_path.parent))
    
    # Print header
    print(f"Impact Analysis: {symbol_name} in {target_file}")
    print("=" * 80)
    print()
    
    # Build config for analysis with deeper search for cross-package calls
    config = MapperConfig(
        max_depth=10,  # Deep search to find all callers across packages
        max_file_size=args.max_file_size if args.max_file_size else 1024 * 1024,
        respect_gitignore=not args.no_gitignore if hasattr(args, 'no_gitignore') else True,
        ignore_file=args.ignore_file if hasattr(args, 'ignore_file') and not getattr(args, 'no_gitignore', False) else ".gitignore",
        languages=args.languages.split(",") if hasattr(args, 'languages') and args.languages else None,
        parallel_workers=getattr(args, 'parallel', 4),
        verbose=getattr(args, 'verbose', False)
    )
    
    # Analyze the codebase
    if args.verbose:
        print("Analyzing codebase...", file=sys.stderr)
    
    mapper = CodeMapper(config)
    results = mapper.map_paths(search_paths)
    
    # Find the symbol definition
    target_file_info = None
    for file_info in results['files']:
        if Path(file_info['path']).resolve() == target_path:
            target_file_info = file_info
            break
    
    if not target_file_info:
        print(f"Error: Could not analyze {target_file}", file=sys.stderr)
        return 1
    
    symbol_def = find_symbol_in_file(target_file_info, symbol_name)
    
    if not symbol_def:
        print(f"Warning: Symbol '{symbol_name}' not found in {target_file}")
        print("Searching entire codebase for this symbol...")
        print()
        
        # Search all files
        all_defs = []
        for file_info in results['files']:
            definitions = file_info.get('map', {}).get('definitions', [])
            found = find_symbol_in_definitions(definitions, symbol_name)
            if found:
                for f in found:
                    all_defs.append({
                        'file': file_info['path'],
                        **f
                    })
        
        if all_defs:
            print(f"Found {len(all_defs)} definition(s) of '{symbol_name}':")
            for d in all_defs:
                parent_str = f" (in {d['parent']})" if d['parent'] else ""
                print(f"  {d['file']}:{d['line']} - {d['type']}{parent_str}")
                print(f"     {d['signature']}")
        else:
            print(f"No definitions of '{symbol_name}' found in codebase.")
        
        return 0
    
    # Display symbol information
    print("Symbol Definition:")
    print(f"   File: {target_file}")
    print(f"   Line: {symbol_def['line']}")
    print(f"   Type: {symbol_def['type']}")
    print(f"   Signature: {symbol_def['signature'][:100]}")
    print()
    
    # Find files that import this module
    importers = find_importers(results, str(target_path))
    
    if importers:
        print(f"Files that IMPORT this module ({len(importers)}):")
        for imp in importers:
            print(f"   - {imp['file']}")
            print(f"     {imp['import']}")
        print()
    
    # Find files that call this symbol
    callers = find_callers(results, symbol_name, str(target_path))

    if callers:
        print(f"Files that CALL '{symbol_name}' ({len(callers)}):")
        for caller in callers:
            print(f"   - {caller['file']}")
            print(f"     Calls: {caller['call']}")
        print()
    
    # Analyze what the symbol depends on
    calls = target_file_info.get('map', {}).get('calls', [])
    imports = target_file_info.get('map', {}).get('imports', [])
    language = target_file_info.get('language', 'unknown')
    
    # Filter to show only internal/project dependencies
    internal_imports = []
    stdlib_imports_count = 0
    for imp in imports:
        if is_standard_library_import(imp, language):
            stdlib_imports_count += 1
        else:
            internal_imports.append(imp)
    
    internal_calls = []
    stdlib_calls_count = 0
    for call in calls:
        if is_standard_library_call(call, language):
            stdlib_calls_count += 1
        else:
            internal_calls.append(call)
    
    if internal_imports:
        print(f"Internal Dependencies ({len(internal_imports)}):")
        for imp in internal_imports[:10]:
            print(f"   - {imp}")
        if len(internal_imports) > 10:
            print(f"   ... and {len(internal_imports) - 10} more")
        if stdlib_imports_count > 0:
            print(f"   ({stdlib_imports_count} standard library imports hidden)")
        print()
    
    if internal_calls:
        print(f"Internal Function Calls ({len(internal_calls)}):")
        for call in internal_calls[:15]:
            print(f"   - {call}")
        if len(internal_calls) > 15:
            print(f"   ... and {len(internal_calls) - 15} more")
        if stdlib_calls_count > 0:
            print(f"   ({stdlib_calls_count} standard library calls hidden)")
        print()
    
    # Summary
    print("=" * 80)
    print("Impact Summary:")
    print(f"   Modifying '{symbol_name}' may affect:")
    print(f"   - {len(importers)} file(s) that import this module")
    print(f"   - {len(callers)} file(s) that call this symbol")
    print(f"   - {len(internal_imports)} internal dependencies")
    print(f"   - {len(internal_calls)} internal function calls")
    
    print()
    print("Recommended testing:")
    if importers:
        print(f"   1. Test all importing files: {', '.join([Path(i['file']).name for i in importers[:3]])}")
    if callers:
        print(f"   2. Test all callers of '{symbol_name}'")
    if internal_imports or internal_calls:
        print(f"   3. Verify internal dependencies still work correctly")
    
    return 0
