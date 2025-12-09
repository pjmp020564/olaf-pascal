"""
Contextual Read Tool - Read code with full context of dependencies and relationships

Uses Tree-sitter for syntactic analysis.
"""

import sys
import platform
from pathlib import Path
from typing import List, Dict, Any, Set, Optional, Tuple

# Ensure UTF-8 output on Windows
if platform.system() == "Windows":
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

try:
    from .mapper import CodeMapper
    from .config import MapperConfig
    from .parser import TreeSitterParser
except ImportError:
    from mapper import CodeMapper
    from config import MapperConfig
    from parser import TreeSitterParser


# Standard library and common framework patterns to exclude
STANDARD_LIBRARY_PATTERNS = {
    'python': {
        # Built-in functions
        'print', 'len', 'range', 'enumerate', 'zip', 'map', 'filter', 'sorted',
        'open', 'input', 'type', 'isinstance', 'hasattr', 'getattr', 'setattr',
        'int', 'str', 'float', 'bool', 'list', 'dict', 'set', 'tuple',
        'abs', 'min', 'max', 'sum', 'any', 'all', 'next', 'iter',
        # Common stdlib modules
        'Path', 'datetime', 'timedelta', 'date', 'time',
        'json.loads', 'json.dumps', 'json.load', 'json.dump',
        're.compile', 're.match', 're.search', 're.findall', 're.sub',
        'os.path', 'os.walk', 'os.listdir', 'os.makedirs', 'os.remove',
        'sys.exit', 'sys.argv', 'sys.stdout', 'sys.stderr',
        'logging.info', 'logging.debug', 'logging.error', 'logging.warning',
        'urllib', 'requests.get', 'requests.post',
    },
    'javascript': {
        'console.log', 'console.error', 'console.warn', 'console.info',
        'JSON.parse', 'JSON.stringify',
        'Object.keys', 'Object.values', 'Object.entries', 'Object.assign',
        'Array.from', 'Array.isArray',
        'Math.floor', 'Math.ceil', 'Math.round', 'Math.max', 'Math.min',
        'parseInt', 'parseFloat', 'isNaN', 'isFinite',
        'setTimeout', 'setInterval', 'clearTimeout', 'clearInterval',
        'Promise.resolve', 'Promise.reject', 'Promise.all',
    },
    'typescript': {
        'console.log', 'console.error', 'console.warn', 'console.info',
        'JSON.parse', 'JSON.stringify',
        'Object.keys', 'Object.values', 'Object.entries', 'Object.assign',
        'Array.from', 'Array.isArray',
        'Math.floor', 'Math.ceil', 'Math.round', 'Math.max', 'Math.min',
        'parseInt', 'parseFloat', 'isNaN', 'isFinite',
        'setTimeout', 'setInterval', 'clearTimeout', 'clearInterval',
        'Promise.resolve', 'Promise.reject', 'Promise.all',
    },
    'java': {
        'System.out.println', 'System.err.println',
        'Integer.parseInt', 'Integer.valueOf',
        'String.valueOf', 'String.format',
        'Math.max', 'Math.min', 'Math.abs', 'Math.floor', 'Math.ceil',
        'Arrays.asList', 'Arrays.sort', 'Collections.sort',
    },
    'go': {
        'fmt.Println', 'fmt.Printf', 'fmt.Sprintf',
        'len', 'cap', 'make', 'append', 'copy', 'delete',
        'panic', 'recover',
        'errors.New',
    },
}


def _normalize_call_name(call: Any) -> str:
    """Normalize a call entry (string or structured) to a comparable name string."""
    if isinstance(call, str):
        return call
    if isinstance(call, dict):
        for key in ("name", "symbol", "call", "func", "function"):
            value = call.get(key)
            if isinstance(value, str):
                return value
    return str(call)


def is_standard_library_call(call: Any, language: str) -> bool:
    """Check if a call is to standard library or common framework"""
    patterns = STANDARD_LIBRARY_PATTERNS.get(language, set())
    
    name = _normalize_call_name(call)

    # Direct match
    if name in patterns:
        return True
    
    # Check if it's a method on a standard type (e.g., 'list.append')
    if '.' in name:
        parts = name.split('.')
        # Check first part (module/class)
        if parts[0] in patterns:
            return True
        # Check full path
        if name in patterns:
            return True
    
    # Common framework prefixes to exclude
    framework_prefixes = [
        'http.', 'https.', 'urllib.', 'requests.',  # HTTP libraries
        'pytest.', 'unittest.', 'mock.',  # Testing frameworks
        'logging.', 'logger.',  # Logging
        'typing.',  # Type hints
    ]
    
    for prefix in framework_prefixes:
        if name.startswith(prefix):
            return True
    
    return False


def filter_application_calls(calls: List[Any], language: str, project_symbols: Set[str]) -> List[Any]:
    """Filter calls to show only application-specific ones"""
    filtered = []
    
    for call in calls:
        name = _normalize_call_name(call)
        # Skip standard library
        if is_standard_library_call(name, language):
            continue
        
        # Include if it matches a known symbol in the project
        if any(symbol in name for symbol in project_symbols):
            filtered.append(call)
            continue
        
        # Include if it looks like application code (has meaningful name, not too generic)
        # Exclude single-letter or very short names (likely parameters/variables)
        base_name = name.split('.')[-1]
        if len(base_name) > 2 and not base_name.isupper():  # Not a constant
            filtered.append(call)
    
    return filtered


def read_file_lines(file_path: Path, start_line: int, end_line: int) -> str:
    """Read specific lines from a file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            return ''.join(lines[start_line-1:end_line])
    except Exception as e:
        return f"Error reading file: {e}"


def find_symbol_location(file_info: Dict[str, Any], symbol_name: str) -> Optional[Tuple[int, int, Dict]]:
    """Find the start and end lines of a symbol definition"""
    
    def search_definitions(definitions: List[Dict], depth: int = 0) -> Optional[Tuple[int, int, Dict]]:
        for defn in definitions:
            sig = defn['signature']
            
            # Check if this is the target symbol
            if symbol_name in sig:
                if f"class {symbol_name}" in sig or \
                   f"def {symbol_name}" in sig or \
                   f"function {symbol_name}" in sig or \
                   f"{symbol_name}(" in sig or \
                   f"{symbol_name}:" in sig:
                    
                    # Estimate end line (we don't track it directly, so use heuristic)
                    start = defn['line']
                    end = start + 50  # Default estimate
                    
                    # If it has children, the end is after the last child
                    if 'children' in defn and defn['children']:
                        last_child_line = max(c['line'] for c in defn['children'])
                        end = last_child_line + 10
                    
                    return (start, end, defn)
            
            # Search in children
            if 'children' in defn and defn['children']:
                result = search_definitions(defn['children'], depth + 1)
                if result:
                    return result
        return None


def find_related_code(symbol_name: str, file_path: str, results: Dict[str, Any], 
                     filter_stdlib: bool = True, language: str = 'python') -> List[Dict]:
    """Find all code segments related to a symbol"""
    related = []
    
    # Collect all project symbols for filtering
    project_symbols = set()
    if filter_stdlib:
        for file_info in results['files']:
            definitions = file_info.get('map', {}).get('definitions', [])
            _collect_symbols(definitions, project_symbols)
        project_symbols.add(symbol_name)
    
    for file_info in results['files']:
        current_file = file_info['path']
        
        # Check imports - does this file import the module containing our symbol?
        imports = file_info.get('map', {}).get('imports', [])
        for imp in imports:
            if Path(file_path).stem in imp or symbol_name in imp:
                # Filter out standard library imports
                if filter_stdlib and is_standard_library_call(imp, language):
                    continue
                
                related.append({
                    'file': current_file,
                    'type': 'imports',
                    'relationship': 'IMPORTS this module',
                    'code': imp,
                    'line': None
                })
        
        # Check calls - does this file call our symbol?
        calls = file_info.get('map', {}).get('calls', [])
        for call in calls:
            call_name = _normalize_call_name(call)
            if symbol_name in call_name:
                # Filter standard library calls
                if filter_stdlib and is_standard_library_call(call_name, language):
                    continue
                
                # Find where this call is made (search definitions for context)
                definitions = file_info.get('map', {}).get('definitions', [])
                call_context = find_call_in_definitions(definitions, symbol_name)
                
                related.append({
                    'file': current_file,
                    'type': 'calls',
                    'relationship': 'CALLS this symbol',
                    'code': call,
                    'line': call_context['line'] if call_context else None,
                    'context': call_context
                })
    
    return related


def _collect_symbols(definitions: List[Dict], symbols: Set[str]):
    """Recursively collect all symbol names from definitions"""
    for defn in definitions:
        sig = defn['signature']
        # Extract symbol name from signature
        if 'class ' in sig:
            parts = sig.split('class ')[1].split('(')[0].split(':')[0].strip()
            symbols.add(parts)
        elif 'def ' in sig or 'function ' in sig:
            if 'def ' in sig:
                parts = sig.split('def ')[1].split('(')[0].strip()
            else:
                parts = sig.split('function ')[1].split('(')[0].strip()
            symbols.add(parts)
        
        # Recurse into children
        if 'children' in defn and defn['children']:
            _collect_symbols(defn['children'], symbols)


def find_call_in_definitions(definitions: List[Dict], symbol_name: str, parent: str = None) -> Optional[Dict]:
    """Find which function/class contains a call to the symbol"""
    for defn in definitions:
        sig = defn['signature']
        # Simple heuristic: if the symbol name appears in the signature area, it might be called
        # This is imperfect but useful for context
        
        # Check children first (more specific)
        if 'children' in defn and defn['children']:
            result = find_call_in_definitions(defn['children'], symbol_name, sig.split('(')[0].split()[-1])
            if result:
                return result
        
        # Return this definition as context
        if defn['type'] in ('function_definition', 'method_definition'):
            return {
                'line': defn['line'],
                'signature': sig.split('\n')[0][:100],
                'parent': parent
            }
    
    return None


def find_modifications(symbol_name: str, file_path: str, results: Dict[str, Any]) -> List[Dict]:
    """Find code that modifies the symbol (assignments, mutations)"""
    modifications = []
    
    # This would require AST analysis to find assignments
    # For now, we'll identify files that import and call the symbol as potential modifiers
    
    for file_info in results['files']:
        current_file = file_info['path']
        imports = file_info.get('map', {}).get('imports', [])
        calls = file_info.get('map', {}).get('calls', [])
        
        # If it both imports and calls, it might modify
        imports_module = any(Path(file_path).stem in imp for imp in imports)
        calls_symbol = any(symbol_name in call for call in calls)
        
        if imports_module and calls_symbol:
            modifications.append({
                'file': current_file,
                'type': 'potentially_modifies',
                'relationship': 'POTENTIALLY MODIFIES (imports and calls)',
                'code': f"Imports module and calls {symbol_name}"
            })
    
    return modifications


def run_contextual_read(args) -> int:
    """Read code with full context of dependencies and relationships"""
    
    # Parse the query: FILE:SYMBOL or FILE:START-END
    if ':' not in args.contextual_read:
        print("Error: Contextual read must be in format FILE:SYMBOL or FILE:START-END", file=sys.stderr)
        print("Example: python run.py --contextual-read 'mapper.py:CodeMapper'", file=sys.stderr)
        print("Example: python run.py --contextual-read 'mapper.py:100-150'", file=sys.stderr)
        return 1
    
    target_file, query = args.contextual_read.split(':', 1)
    
    # Resolve file path
    target_path = Path(target_file).resolve()
    if not target_path.exists():
        print(f"Error: File not found: {target_file}", file=sys.stderr)
        return 1
    
    # Determine if query is line range or symbol name
    is_line_range = '-' in query and query.replace('-', '').isdigit()
    
    if is_line_range:
        start_line, end_line = map(int, query.split('-'))
        symbol_name = f"lines {start_line}-{end_line}"
        read_mode = "line_range"
    else:
        symbol_name = query
        read_mode = "symbol"
    
    # Determine search paths
    # If paths is the default ["."] and not explicitly provided, use the target file
    if args.paths == ["."] or not args.paths:
        # Use the target file itself as the search path
        search_paths = [str(target_path)]
    else:
        search_paths = args.paths
    
    print(f"Contextual Read: {symbol_name} in {target_file}")
    print("=" * 80)
    print()
    
    # Build config for analysis
    config = MapperConfig(
        max_depth=2,
        max_file_size=getattr(args, 'max_file_size', 1024 * 1024),
        respect_gitignore=not getattr(args, 'no_gitignore', False),
        ignore_file=getattr(args, 'ignore_file', '.gitignore') if not getattr(args, 'no_gitignore', False) else None,
        languages=args.languages.split(",") if hasattr(args, 'languages') and args.languages else None,
        parallel_workers=getattr(args, 'parallel', 4),
        verbose=getattr(args, 'verbose', False)
    )
    
    # Analyze the codebase
    if getattr(args, 'verbose', False):
        print("Analyzing codebase...", file=sys.stderr)
    
    mapper = CodeMapper(config)
    results = mapper.map_paths(search_paths)
    
    # Determine language for filtering
    language = target_path.suffix[1:] if target_path.suffix else 'python'
    if language in ('js', 'jsx'):
        language = 'javascript'
    elif language in ('ts', 'tsx'):
        language = 'typescript'
    elif language == 'py':
        language = 'python'
    
    # Check if we should filter stdlib (default: yes)
    filter_stdlib = not getattr(args, 'show_all_calls', False)
    
    if getattr(args, 'show_all_calls', False) and getattr(args, 'verbose', False):
        print(f"Note: Showing ALL calls including standard library", file=sys.stderr)
    
    # Find the target file
    target_file_info = None
    for file_info in results['files']:
        file_path_resolved = Path(file_info['path']).resolve()
        if file_path_resolved == target_path:
            target_file_info = file_info
            break
    
    if not target_file_info:
        print(f"Error: Could not analyze {target_file}", file=sys.stderr)
        return 1
    
    # Get the code segment
    if read_mode == "symbol":
        location = find_symbol_location(target_file_info, symbol_name)
        if not location:
            print(f"Warning: Symbol '{symbol_name}' not found in {target_file} (as definition)")
            
            # Check if symbol is USED in this file (calls/imports)
            calls = target_file_info.get('map', {}).get('calls', [])
            matching_calls = [c for c in calls if symbol_name in c]
            if matching_calls:
                print(f"\nHowever, found {len(matching_calls)} CALL(S) to '{symbol_name}' in this file:")
                for call in matching_calls[:3]:
                    print(f"  - {call}")
                print("\nSearching other files for definition...")
            
            # Search entire codebase for definition
            found_elsewhere = []
            for file_info in results['files']:
                if file_info['path'] == str(target_path):
                    continue
                loc = find_symbol_location(file_info, symbol_name)
                if loc:
                    found_elsewhere.append((file_info['path'], loc))
            
            if found_elsewhere:
                print(f"\nFound '{symbol_name}' defined in {len(found_elsewhere)} other file(s):")
                for fpath, (sline, eline, defn) in found_elsewhere[:5]:
                    print(f"  → {fpath}:{sline}")
                    print(f"    Type: {defn['type']}")
                    sig = defn['signature'].split('\n')[0][:80]
                    print(f"    Signature: {sig}")
                print(f"\nTry: python run.py --contextual-read '{found_elsewhere[0][0]}:{symbol_name}'")
            else:
                print("\nSymbol not found in any analyzed files.")
            
            print("\nAvailable symbols in this file:")
            definitions = target_file_info.get('map', {}).get('definitions', [])
            for defn in definitions[:10]:
                sig = defn['signature'].split('\n')[0][:80]
                print(f"  - {defn['type']}: {sig} (line {defn['line']})")
            return 1
        
        start_line, end_line, definition = location
        print(f"Symbol Definition:")
        print(f"  Type: {definition['type']}")
        print(f"  Line: {definition['line']}")
        print(f"  Signature: {definition['signature'][:100]}")
        print()
    else:
        # Use provided line range
        definition = None
    
    # Read the actual code
    code = read_file_lines(target_path, start_line, end_line)
    print(f"Code ({target_file}:{start_line}-{end_line}):")
    print("-" * 80)
    print(code)
    print("-" * 80)
    print()
    
    # Find dependencies of this file (with filtering)
    imports = target_file_info.get('map', {}).get('imports', [])
    calls = target_file_info.get('map', {}).get('calls', [])
    
    # Store original counts before filtering
    orig_imports_count = len(imports)
    orig_calls_count = len(calls)
    
    # Filter if requested
    if filter_stdlib:
        project_symbols = set()
        for file_info in results['files']:
            definitions = file_info.get('map', {}).get('definitions', [])
            _collect_symbols(definitions, project_symbols)
        
        imports = [imp for imp in imports if not is_standard_library_call(imp, language)]
        calls = filter_application_calls(calls, language, project_symbols)
    
    if imports:
        print(f"DEPENDS ON ({len(imports)} imports):")
        if filter_stdlib and orig_imports_count > len(imports):
            print(f"  ({orig_imports_count - len(imports)} standard library imports hidden. Use --show-all-calls to see all)")
        for imp in imports:
            print(f"  - {imp}")
        print()
    
    if calls:
        print(f"CALLS ({len(calls)} function calls):")
        if filter_stdlib and orig_calls_count > len(calls):
            print(f"  ({orig_calls_count - len(calls)} standard library calls hidden. Use --show-all-calls to see all)")
        for call in calls[:20]:
            print(f"  - {call}")
        if len(calls) > 20:
            print(f"  ... and {len(calls) - 20} more")
        print()
    
    # Find related code segments
    if read_mode == "symbol":
        related = find_related_code(symbol_name, str(target_path), results, 
                                   filter_stdlib=filter_stdlib, language=language)
        
        if related:
            print(f"RELATED CODE SEGMENTS:")
            print("=" * 80)
            
            # Group by relationship type
            imports_related = [r for r in related if r['type'] == 'imports']
            calls_related = [r for r in related if r['type'] == 'calls']
            
            if imports_related:
                print(f"\nFiles that IMPORT this module ({len(imports_related)}):")
                for rel in imports_related:
                    print(f"\n  {rel['file']}")
                    print(f"    Relationship: {rel['relationship']}")
                    print(f"    Code: {rel['code']}")
            
            if calls_related:
                print(f"\nFiles that CALL '{symbol_name}' ({len(calls_related)}):")
                for rel in calls_related:
                    print(f"\n  {rel['file']}")
                    if rel['line']:
                        print(f"    Line: {rel['line']}")
                    if rel.get('context'):
                        print(f"    Context: {rel['context']['signature']}")
                        if rel['context'].get('parent'):
                            print(f"    Parent: {rel['context']['parent']}")
                    print(f"    Relationship: {rel['relationship']}")
                    print(f"    Call: {rel['code']}")
                    
                    # Optionally show the actual code
                    if getattr(args, 'show_related_code', False):
                        file_path = Path(rel['file'])
                        if file_path.exists() and rel['line']:
                            related_code = read_file_lines(file_path, 
                                                          max(1, rel['line'] - 2), 
                                                          rel['line'] + 5)
                            print(f"    Code snippet:")
                            for line in related_code.split('\n'):
                                print(f"      {line}")
        
        # Find potential modifications
        modifications = find_modifications(symbol_name, str(target_path), results)
        if modifications:
            print(f"\nPotentially MODIFIES this symbol ({len(modifications)}):")
            for mod in modifications:
                print(f"  - {mod['file']}")
                print(f"    {mod['relationship']}")
    
    # Summary
    print()
    print("=" * 80)
    print("SUMMARY:")
    print(f"  Read: {target_file}:{start_line}-{end_line}")
    if imports:
        print(f"  Dependencies: {len(imports)} imports")
    if calls:
        print(f"  Calls: {len(calls)} function calls")
    if read_mode == "symbol" and related:
        imports_count = len([r for r in related if r['type'] == 'imports'])
        calls_count = len([r for r in related if r['type'] == 'calls'])
        print(f"  Used by: {imports_count} importers, {calls_count} callers")
    
    return 0
