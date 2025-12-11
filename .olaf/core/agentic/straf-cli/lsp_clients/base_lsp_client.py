"""Base LSP client interface."""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from pathlib import Path


class BaseLSPClient(ABC):
    """Abstract base class for language-specific LSP clients."""
    
    def __init__(self, workspace_root: Path):
        self.workspace_root = workspace_root
        self.server_process = None
        self.initialized = False
    
    @abstractmethod
    async def start(self) -> None:
        """Start the LSP server."""
        pass
    
    @abstractmethod
    async def stop(self) -> None:
        """Stop the LSP server."""
        pass
    
    @abstractmethod
    async def get_references(self, file_path: Path, line: int, character: int) -> List[Dict[str, Any]]:
        """Get all references to a symbol at the given position."""
        pass
    
    @abstractmethod
    async def get_definition(self, file_path: Path, line: int, character: int) -> Optional[Dict[str, Any]]:
        """Get the definition of a symbol at the given position."""
        pass
    
    @abstractmethod
    async def get_symbols(self, file_path: Path) -> List[Dict[str, Any]]:
        """Get all symbols in a file."""
        pass
    
    @abstractmethod
    async def rename_symbol(self, file_path: Path, line: int, character: int, new_name: str) -> Dict[str, Any]:
        """Rename a symbol at the given position."""
        pass
    
    @abstractmethod
    async def get_call_hierarchy_incoming(self, file_path: Path, line: int, character: int) -> List[Dict[str, Any]]:
        """Get incoming calls (callers) for a symbol at the given position."""
        pass
    
    @abstractmethod
    async def get_call_hierarchy_outgoing(self, file_path: Path, line: int, character: int) -> List[Dict[str, Any]]:
        """Get outgoing calls (callees) for a symbol at the given position."""
        pass
    
    @abstractmethod
    async def get_type_hierarchy(self, file_path: Path, line: int, character: int) -> Optional[Dict[str, Any]]:
        """Get type hierarchy for a symbol at the given position."""
        pass
    
    @abstractmethod
    async def get_implementation_locations(self, file_path: Path, line: int, character: int) -> List[Dict[str, Any]]:
        """Get implementation locations for an interface/abstract method."""
        pass
    
    @abstractmethod
    def supports_language(self, language: str) -> bool:
        """Check if this client supports the given language."""
        pass
