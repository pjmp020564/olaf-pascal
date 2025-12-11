"""LSP client pool for managing multiple language servers."""

import asyncio
from pathlib import Path
from typing import Dict, Optional, List, Any
from .base_lsp_client import BaseLSPClient
from .java_lsp_client import JavaLSPClient
from .python_lsp_client import PythonLSPClient
from .typescript_lsp_client import TypeScriptLSPClient
from .csharp_lsp_client import CSharpLSPClient


class LSPClientPool:
    """Pool of LSP clients for different languages."""
    
    def __init__(self, workspace_root):
        # Accept both str and Path
        self.workspace_root = Path(workspace_root) if isinstance(workspace_root, str) else workspace_root
        self.clients: Dict[str, BaseLSPClient] = {}
        self._initialize_clients()
    
    def _initialize_clients(self) -> None:
        """Initialize available LSP clients."""
        client_classes = [
            JavaLSPClient,
            PythonLSPClient,
            TypeScriptLSPClient,
            CSharpLSPClient,
        ]
        
        for client_class in client_classes:
            try:
                client = client_class(self.workspace_root)
                # Register by supported languages
                for lang in self._get_supported_languages(client):
                    self.clients[lang] = client
            except Exception as e:
                print(f"Warning: Could not initialize {client_class.__name__}: {e}")
    
    def _get_supported_languages(self, client: BaseLSPClient) -> List[str]:
        """Get list of languages supported by a client."""
        # This is a simple heuristic - should be improved
        languages = ['java', 'python', 'typescript', 'javascript', 'csharp']
        return [lang for lang in languages if client.supports_language(lang)]
    
    async def start_all(self) -> None:
        """Start all LSP servers."""
        tasks = [client.start() for client in set(self.clients.values())]
        await asyncio.gather(*tasks, return_exceptions=True)
    
    async def stop_all(self) -> None:
        """Stop all LSP servers."""
        tasks = [client.stop() for client in set(self.clients.values())]
        await asyncio.gather(*tasks, return_exceptions=True)
    
    def get_client(self, language: str) -> Optional[BaseLSPClient]:
        """Get LSP client for a specific language."""
        return self.clients.get(language.lower())
    
    async def get_references(self, file_path: Path, line: int, character: int, language: str) -> List[Dict[str, Any]]:
        """Get references using appropriate LSP client."""
        client = self.get_client(language)
        if not client:
            return []
        return await client.get_references(file_path, line, character)
    
    async def get_definition(self, file_path: Path, line: int, character: int, language: str) -> Optional[Dict[str, Any]]:
        """Get definition using appropriate LSP client."""
        client = self.get_client(language)
        if not client:
            return None
        return await client.get_definition(file_path, line, character)
    
    async def get_symbols(self, file_path: Path, language: str) -> List[Dict[str, Any]]:
        """Get symbols using appropriate LSP client."""
        client = self.get_client(language)
        if not client:
            return []
        return await client.get_symbols(file_path)
    
    async def rename_symbol(self, file_path: Path, line: int, character: int, new_name: str, language: str) -> Dict[str, Any]:
        """Rename symbol using appropriate LSP client."""
        client = self.get_client(language)
        if not client:
            return {}
        return await client.rename_symbol(file_path, line, character, new_name)
