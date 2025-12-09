"""
Core mapping functionality
"""

import os
from pathlib import Path
from typing import List, Dict, Optional, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
import pathspec

try:
    from .config import MapperConfig, LANGUAGE_EXTENSIONS, SKIP_EXTENSIONS, SKIP_DIRECTORIES
    from .parser import TreeSitterParser, FileMap
except ImportError:
    from config import MapperConfig, LANGUAGE_EXTENSIONS, SKIP_EXTENSIONS, SKIP_DIRECTORIES
    from parser import TreeSitterParser, FileMap


class CodeMapper:
    """Main code mapper class"""
    
    def __init__(self, config: MapperConfig):
        self.config = config
        self.parser = TreeSitterParser(config)
        self.gitignore_spec = None
        
        # Load gitignore if requested
        if config.respect_gitignore and config.ignore_file:
            self._load_gitignore()
    
    def _load_gitignore(self):
        """Load .gitignore patterns"""
        patterns = []
        
        # Try to find .gitignore in current directory and parents
        current = Path.cwd()
        for parent in [current] + list(current.parents):
            gitignore_path = parent / self.config.ignore_file
            if gitignore_path.exists():
                try:
                    with open(gitignore_path, 'r', encoding='utf-8') as f:
                        patterns.extend(f.read().splitlines())
                except Exception as e:
                    if self.config.verbose:
                        print(f"Warning: Could not read {gitignore_path}: {e}")
        
        if patterns:
            self.gitignore_spec = pathspec.PathSpec.from_lines('gitwildmatch', patterns)
    
    def _should_skip_path(self, path: Path) -> bool:
        """Check if a path should be skipped"""
        
        # Don't skip hidden files/directories - let gitignore and language filters handle it
        # Only skip .git itself to avoid scanning git internals
        if path.name == '.git':
            return True
        
        # Skip based on gitignore
        if self.gitignore_spec:
            try:
                rel_path = path.relative_to(Path.cwd())
                if self.gitignore_spec.match_file(str(rel_path)):
                    return True
            except ValueError:
                pass  # Not relative to cwd
        
        # Skip directories (safe check for broken symlinks)
        try:
            if path.is_dir() and path.name in SKIP_DIRECTORIES:
                return True
        except (OSError, PermissionError):
            return True  # Skip broken symlinks
        
        # Skip by extension
        if path.is_file() and path.suffix.lower() in SKIP_EXTENSIONS:
            return True
        
        return False
    
    def _get_language_for_file(self, path: Path) -> Optional[str]:
        """Determine language for a file"""
        ext = path.suffix.lower()
        name_lower = path.name.lower()

        # Special cases for files identified by name (no extension or special names)
        if name_lower.startswith('dockerfile') or name_lower == 'containerfile':
            return 'dockerfile'
        if name_lower == 'makefile' or name_lower == 'gnumakefile':
            return 'makefile'
        if name_lower == 'jenkinsfile':
            return 'jenkinsfile'

        # Check extension mapping
        for lang, exts in LANGUAGE_EXTENSIONS.items():
            if ext in exts:
                # If user specified languages, filter
                if self.config.languages and lang not in self.config.languages:
                    return None
                return lang

        return None
    
    def _discover_files(self, paths: List[str]) -> List[Path]:
        """Discover all files to process"""
        files = []
        
        for path_str in paths:
            path = Path(path_str).resolve()
            
            if not path.exists():
                if self.config.verbose:
                    print(f"Warning: Path does not exist: {path}")
                continue
            
            if path.is_file():
                if not self._should_skip_path(path):
                    files.append(path)
            else:
                # Recursively walk directory
                files.extend(self._walk_directory(path, depth=0))
        
        return files
    
    def _walk_directory(self, directory: Path, depth: int) -> List[Path]:
        """Recursively walk a directory"""
        files = []
        
        # Check depth limit
        if self.config.max_depth is not None and depth >= self.config.max_depth:
            return files
        
        try:
            for entry in sorted(directory.iterdir()):
                if self._should_skip_path(entry):
                    continue
                
                if entry.is_file():
                    # Check if it's a supported language
                    if self._get_language_for_file(entry):
                        files.append(entry)
                elif entry.is_dir():
                    files.extend(self._walk_directory(entry, depth + 1))
        except PermissionError:
            if self.config.verbose:
                print(f"Warning: Permission denied: {directory}")
        
        return files
    
    def _process_file(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """Process a single file"""
        try:
            # Check file size
            size = file_path.stat().st_size
            if size > self.config.max_file_size:
                if self.config.verbose:
                    print(f"Skipping {file_path}: too large ({size} bytes)")
                return None
            
            # Get language
            language = self._get_language_for_file(file_path)
            if not language:
                return None
            
            # Read file content
            try:
                content = file_path.read_bytes()
            except Exception as e:
                if self.config.verbose:
                    print(f"Error reading {file_path}: {e}")
                return None
            
            # Parse with tree-sitter
            file_map = self.parser.parse_file(str(file_path), content, language)

            # Only include files that Tree-sitter can actually parse
            if file_map is None:
                return None

            return {
                'path': str(file_path),
                'language': language,
                'size': size,
                'map': file_map.to_dict()
            }
            
        except Exception as e:
            if self.config.verbose:
                print(f"Error processing {file_path}: {e}")
            return None
    
    def map_paths(self, paths: List[str]) -> Dict[str, Any]:
        """Map all specified paths"""
        
        if self.config.verbose:
            print(f"Discovering files in {len(paths)} path(s)...")
        
        # Discover files
        files = self._discover_files(paths)
        
        if self.config.verbose:
            print(f"Found {len(files)} files to process")
        
        # Process files in parallel
        results = []
        with ThreadPoolExecutor(max_workers=self.config.parallel_workers) as executor:
            futures = {executor.submit(self._process_file, f): f for f in files}
            
            for future in as_completed(futures):
                result = future.result()
                if result:
                    results.append(result)
        
        if self.config.verbose:
            print(f"Successfully processed {len(results)} files")
        
        return {
            'files': results,
            'total_files': len(results),
            'config': {
                'max_depth': self.config.max_depth,
                'max_file_size': self.config.max_file_size,
                'include_comments': self.config.include_comments,
                'languages': self.config.languages,
            }
        }
