"""
Memory Manager - Persistent memory across CLI invocations

This module provides memory persistence capabilities for the Strands CLI,
allowing agents to maintain context across multiple command invocations.

Key Features:
- File-based memory storage
- Scoped memory (global, command-specific, session-specific)
- TTL (time-to-live) support for automatic expiration
- Thread-safe operations
- Memory cleanup and maintenance

Usage Examples:
    # Initialize memory manager
    memory = MemoryManager(memory_dir='.strands_memory')
    
    # Store global memory
    memory.store('user_preferences', {'theme': 'dark', 'verbose': True})
    
    # Store command-specific memory
    memory.store('last_analysis', analysis_result, scope='analyze')
    
    # Store session memory with TTL
    memory.store('temp_data', data, scope='session', ttl=3600)
    
    # Retrieve memory
    prefs = memory.retrieve('user_preferences')
    
    # List all keys in a scope
    keys = memory.list_keys(scope='analyze')
    
    # Clear expired entries
    memory.cleanup()

Requirements: 4.5, 4.6
"""

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime
import threading


class MemoryManager:
    """
    Manages persistent memory storage for CLI invocations
    
    Memory is organized into scopes:
    - 'global': Shared across all commands and sessions
    - Command-specific: Scoped to a particular command (e.g., 'analyze', 'ask')
    - 'session': Temporary memory for current session only
    
    Each memory entry can have an optional TTL (time-to-live) for automatic expiration.
    """
    
    def __init__(self, memory_dir: str = '.strands_memory'):
        """
        Initialize the memory manager
        
        Args:
            memory_dir: Directory to store memory files
        """
        self.memory_dir = Path(memory_dir)
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        
        # Thread lock for safe concurrent access
        self._lock = threading.Lock()
        
        # Session ID for session-scoped memory
        self.session_id = str(int(time.time()))
        
        # In-memory cache for performance
        self._cache: Dict[str, Dict[str, Any]] = {}
    
    def _get_file_path(self, scope: str = 'global') -> Path:
        """
        Get the file path for a memory scope
        
        Args:
            scope: Memory scope ('global', command name, or 'session')
            
        Returns:
            Path to the memory file
        """
        if scope == 'session':
            filename = f"session_{self.session_id}.json"
        else:
            filename = f"{scope}.json"
        
        return self.memory_dir / filename
    
    def _load_scope(self, scope: str) -> Dict[str, Any]:
        """
        Load memory entries for a scope from disk
        
        Args:
            scope: Memory scope to load
            
        Returns:
            Dictionary of memory entries
        """
        file_path = self._get_file_path(scope)
        
        if not file_path.exists():
            return {}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            # If file is corrupted, return empty dict
            return {}
    
    def _save_scope(self, scope: str, data: Dict[str, Any]):
        """
        Save memory entries for a scope to disk
        
        Args:
            scope: Memory scope to save
            data: Dictionary of memory entries
        """
        file_path = self._get_file_path(scope)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except IOError as e:
            raise IOError(f"Failed to save memory to {file_path}: {e}")
    
    def store(
        self,
        key: str,
        value: Any,
        scope: str = 'global',
        ttl: Optional[int] = None
    ):
        """
        Store a value in memory
        
        Args:
            key: Memory key
            value: Value to store (must be JSON-serializable)
            scope: Memory scope ('global', command name, or 'session')
            ttl: Time-to-live in seconds (optional)
        
        Raises:
            ValueError: If value is not JSON-serializable
            IOError: If unable to write to disk
        """
        with self._lock:
            # Load current scope data
            scope_data = self._load_scope(scope)
            
            # Create memory entry
            entry = {
                'value': value,
                'timestamp': time.time(),
                'ttl': ttl
            }
            
            # Store in scope
            scope_data[key] = entry
            
            # Save to disk
            self._save_scope(scope, scope_data)
            
            # Update cache
            if scope not in self._cache:
                self._cache[scope] = {}
            self._cache[scope][key] = entry
    
    def retrieve(
        self,
        key: str,
        scope: str = 'global',
        default: Any = None
    ) -> Any:
        """
        Retrieve a value from memory
        
        Args:
            key: Memory key
            scope: Memory scope ('global', command name, or 'session')
            default: Default value if key not found or expired
            
        Returns:
            Stored value or default if not found/expired
        """
        with self._lock:
            # Check cache first
            if scope in self._cache and key in self._cache[scope]:
                entry = self._cache[scope][key]
            else:
                # Load from disk
                scope_data = self._load_scope(scope)
                entry = scope_data.get(key)
                
                if entry:
                    # Update cache
                    if scope not in self._cache:
                        self._cache[scope] = {}
                    self._cache[scope][key] = entry
            
            if not entry:
                return default
            
            # Check TTL
            if entry.get('ttl'):
                age = time.time() - entry['timestamp']
                if age > entry['ttl']:
                    # Entry expired
                    self.delete(key, scope)
                    return default
            
            return entry['value']
    
    def delete(self, key: str, scope: str = 'global'):
        """
        Delete a memory entry
        
        Args:
            key: Memory key to delete
            scope: Memory scope
        """
        with self._lock:
            # Load scope data
            scope_data = self._load_scope(scope)
            
            # Remove key if exists
            if key in scope_data:
                del scope_data[key]
                self._save_scope(scope, scope_data)
            
            # Remove from cache
            if scope in self._cache and key in self._cache[scope]:
                del self._cache[scope][key]
    
    def list_keys(self, scope: str = 'global') -> List[str]:
        """
        List all keys in a memory scope
        
        Args:
            scope: Memory scope to list
            
        Returns:
            List of memory keys
        """
        with self._lock:
            scope_data = self._load_scope(scope)
            return list(scope_data.keys())
    
    def clear_scope(self, scope: str = 'global'):
        """
        Clear all memory entries in a scope
        
        Args:
            scope: Memory scope to clear
        """
        with self._lock:
            file_path = self._get_file_path(scope)
            
            # Remove file
            if file_path.exists():
                file_path.unlink()
            
            # Clear cache
            if scope in self._cache:
                del self._cache[scope]
    
    def cleanup(self):
        """
        Remove expired memory entries across all scopes
        
        This should be called periodically to prevent memory buildup.
        """
        with self._lock:
            # Get all memory files
            memory_files = list(self.memory_dir.glob('*.json'))
            
            for file_path in memory_files:
                scope = file_path.stem
                
                # Skip session files from other sessions
                if scope.startswith('session_') and scope != f"session_{self.session_id}":
                    # Check if session file is old (> 24 hours)
                    age = time.time() - file_path.stat().st_mtime
                    if age > 86400:  # 24 hours
                        file_path.unlink()
                    continue
                
                # Load and filter expired entries
                scope_data = self._load_scope(scope)
                current_time = time.time()
                
                filtered_data = {}
                for key, entry in scope_data.items():
                    if entry.get('ttl'):
                        age = current_time - entry['timestamp']
                        if age <= entry['ttl']:
                            filtered_data[key] = entry
                    else:
                        filtered_data[key] = entry
                
                # Save filtered data
                if filtered_data:
                    self._save_scope(scope, filtered_data)
                else:
                    # Remove empty scope file
                    if file_path.exists():
                        file_path.unlink()
                
                # Update cache
                if scope in self._cache:
                    self._cache[scope] = filtered_data
    
    def get_metadata(self, key: str, scope: str = 'global') -> Optional[Dict[str, Any]]:
        """
        Get metadata about a memory entry
        
        Args:
            key: Memory key
            scope: Memory scope
            
        Returns:
            Dictionary with metadata (timestamp, ttl, age) or None if not found
        """
        with self._lock:
            scope_data = self._load_scope(scope)
            entry = scope_data.get(key)
            
            if not entry:
                return None
            
            age = time.time() - entry['timestamp']
            
            return {
                'timestamp': entry['timestamp'],
                'created_at': datetime.fromtimestamp(entry['timestamp']).isoformat(),
                'ttl': entry.get('ttl'),
                'age_seconds': age,
                'expired': entry.get('ttl') and age > entry['ttl']
            }
