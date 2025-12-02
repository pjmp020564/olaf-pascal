"""
Base class for language-specific dependency extractors
"""

from abc import ABC, abstractmethod
from typing import List, Tuple
from pathlib import Path


class BaseExtractor(ABC):
    """Base class for language-specific dependency extraction"""
    
    def __init__(self, repo_path: Path):
        self.repo_path = repo_path
        self.module_name = None
    
    @abstractmethod
    def get_file_extensions(self) -> List[str]:
        """Return list of file extensions this extractor handles"""
        pass
    
    @abstractmethod
    def extract_imports(self, file_path: str, source_code: bytes) -> List[str]:
        """
        Extract import statements from source code.
        Returns raw import strings as they appear in the source.
        """
        pass
    
    @abstractmethod
    def normalize_import(self, import_path: str, file_path: str) -> str:
        """
        Normalize an import path to a consistent format.
        
        For Go: "github.com/user/repo/internal/syncer" -> "internal/syncer"
        For Python: "mypackage.module" -> "mypackage/module"
        For JS: "./utils/helper" -> "utils/helper"
        
        Returns the normalized path relative to repo root.
        """
        pass
    
    @abstractmethod
    def is_internal(self, import_path: str) -> bool:
        """
        Determine if an import is internal (same repo) or external.
        Returns True for internal dependencies, False for external.
        """
        pass
    
    def detect_module_info(self):
        """
        Detect module/package information from config files.
        Optional - override if the language has module files (go.mod, package.json, etc.)
        """
        pass
    
    def categorize_import(self, import_path: str, file_path: str) -> Tuple[str, str]:
        """
        Categorize and normalize an import.
        
        Returns:
            Tuple of (category, normalized_path)
            category: "internal" or "external"
            normalized_path: path relative to repo root (for internal) or full path (for external)
        """
        if self.is_internal(import_path):
            normalized = self.normalize_import(import_path, file_path)
            return ("internal", normalized)
        else:
            return ("external", import_path)
