"""
Configuration for the code mapper
"""

from dataclasses import dataclass
from typing import Optional, List


@dataclass
class MapperConfig:
    """Configuration for code mapping"""
    
    # File processing
    max_depth: Optional[int] = None
    max_file_size: int = 1024 * 1024  # 1MB default
    
    # Filtering
    respect_gitignore: bool = True
    ignore_file: Optional[str] = ".gitignore"
    languages: Optional[List[str]] = None  # None = all supported languages
    
    # Output options
    include_comments: bool = False
    include_ast: bool = False  # Include full tree-sitter AST
    
    # Performance
    parallel_workers: int = 4
    
    # Debugging
    verbose: bool = False


# Supported languages and their file extensions
LANGUAGE_EXTENSIONS = {
    "python": [".py", ".pyw"],
    "javascript": [".js", ".mjs", ".cjs"],
    "typescript": [".ts", ".mts", ".cts"],
    "jsx": [".jsx"],
    "tsx": [".tsx"],
    "go": [".go"],
    "rust": [".rs"],
    "java": [".java"],
    "c": [".c", ".h"],
    "cpp": [".cpp", ".hpp", ".cc", ".hh", ".cxx", ".hxx"],
    "csharp": [".cs"],
    "ruby": [".rb"],
    "php": [".php"],
    "bash": [".sh", ".bash"],
    "kotlin": [".kt", ".kts"],
    "swift": [".swift"],
    "scala": [".scala"],
    "lua": [".lua"],
    "perl": [".pl", ".pm"],
    "r": [".r", ".R"],
    "sql": [".sql"],
    "html": [".html", ".htm"],
    "css": [".css", ".scss", ".sass", ".less"],
    # Note: Only include languages that have Tree-sitter grammar support.
    # Structural files (pom.xml, requirements.txt, Dockerfile, etc.) are
    # detected separately by foundation.py's detect_structural_files().
}

# Extensions that should be skipped entirely
SKIP_EXTENSIONS = {
    # Binary
    ".exe", ".dll", ".so", ".dylib", ".bin", ".o", ".a", ".lib",
    # Archives
    ".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar",
    # Images
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".ico", ".webp",
    # Videos
    ".mp4", ".avi", ".mov", ".mkv", ".webm",
    # Audio
    ".mp3", ".wav", ".flac", ".ogg", ".m4a",
    # Fonts
    ".ttf", ".otf", ".woff", ".woff2", ".eot",
    # Other
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
}

# Directories that should always be skipped
SKIP_DIRECTORIES = {
    ".git", ".svn", ".hg", ".bzr",
    "node_modules", ".venv", "venv", "__pycache__",
    ".pytest_cache", ".mypy_cache", ".tox",
    "target", "build", "dist", ".next", ".nuxt",
    ".idea", ".vscode", ".vs",
}
