"""
Workspace utilities for finding project root and standard paths
"""

from pathlib import Path
from typing import Optional


def find_workspace_root(start_path: Optional[Path] = None) -> Optional[Path]:
    """
    Find the workspace root by looking for workspace markers.
    
    Walks up the directory tree from start_path looking for:
    1. .olaf/core/ directory (OLAF workspace with core installed)
    2. .olaf/ directory (OLAF workspace without core)
    3. .git/ directory (Git repository root)
    4. Common project markers (package.json, pyproject.toml, etc.)
    5. Current working directory (ultimate fallback)
    
    Priority: .olaf/core > .olaf > .git > project markers > cwd
    
    Args:
        start_path: Starting directory (defaults to current working directory)
    
    Returns:
        Path to workspace root (never None, falls back to cwd)
    
    Example:
        >>> root = find_workspace_root()
        >>> work_dir = root / ".olaf" / "work"
    """
    if start_path is None:
        start_path = Path.cwd()
    
    current = start_path.resolve()
    
    # Track potential roots by priority
    olaf_with_core = None
    olaf_without_core = None
    git_root = None
    project_root = None
    
    # Common project marker files (in priority order)
    project_markers = [
        'pyproject.toml',    # Python projects
        'package.json',      # Node.js projects
        'Cargo.toml',        # Rust projects
        'go.mod',            # Go projects
        'pom.xml',           # Java Maven projects
        'build.gradle',      # Java Gradle projects
        'Gemfile',           # Ruby projects
        'composer.json',     # PHP projects
        'requirements.txt',  # Python (less specific)
        'setup.py',          # Python (less specific)
    ]
    
    # Walk up the directory tree
    while current.parent != current:
        # Check for .olaf/core (highest priority)
        olaf_path = current / ".olaf"
        if olaf_path.exists() and olaf_path.is_dir():
            if (olaf_path / "core").exists():
                olaf_with_core = current
                break  # Found best match, stop searching
            elif olaf_without_core is None:
                olaf_without_core = current
        
        # Check for .git
        if git_root is None and (current / ".git").exists():
            git_root = current
        
        # Check for project markers
        if project_root is None:
            for marker in project_markers:
                if (current / marker).exists():
                    project_root = current
                    break
        
        current = current.parent
    
    # Return best match found, with cwd as ultimate fallback
    return (olaf_with_core or olaf_without_core or git_root or 
            project_root or start_path.resolve())


def get_workspace_work_dir(subdir: str = "") -> Path:
    """
    Get the workspace work directory (.olaf/work/).
    
    Args:
        subdir: Optional subdirectory within work/ (e.g., "refactor", "staging")
    
    Returns:
        Path to work directory (always succeeds, uses cwd as fallback)
    
    Example:
        >>> work_dir = get_workspace_work_dir("refactor")
        >>> # Returns: /path/to/workspace/.olaf/work/refactor
    """
    root = find_workspace_root()
    
    work_path = root / ".olaf" / "work"
    if subdir:
        work_path = work_path / subdir
    
    return work_path


def get_workspace_olaf_dir() -> Path:
    """
    Get the workspace .olaf directory.
    
    Returns:
        Path to .olaf directory (always succeeds, uses cwd as fallback)
    """
    root = find_workspace_root()
    return root / ".olaf"


def ensure_workspace_dir(subdir: str) -> Path:
    """
    Ensure a directory exists within the workspace .olaf directory.
    
    Args:
        subdir: Subdirectory path relative to .olaf/ (e.g., "work/refactor")
    
    Returns:
        Path to the created directory (always succeeds)
    
    Example:
        >>> refactor_dir = ensure_workspace_dir("work/refactor")
        >>> # Creates and returns: /path/to/workspace/.olaf/work/refactor
    """
    olaf_dir = get_workspace_olaf_dir()
    target_dir = olaf_dir / subdir
    target_dir.mkdir(parents=True, exist_ok=True)
    return target_dir
