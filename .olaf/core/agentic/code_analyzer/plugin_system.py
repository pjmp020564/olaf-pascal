"""
Plugin Architecture for Code Analysis Tools

Each plugin is independent and can be used separately or together.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class PluginResult:
    """Standard result format for all plugins"""
    plugin_name: str
    success: bool
    data: Dict[str, Any]
    errors: List[str] = None
    warnings: List[str] = None
    
    def __post_init__(self):
        if self.errors is None:
            self.errors = []
        if self.warnings is None:
            self.warnings = []


class Plugin(ABC):
    """Base class for all analyzer plugins"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Plugin name"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """What this plugin does"""
        pass
    
    @abstractmethod
    def analyze(self, **kwargs) -> PluginResult:
        """Run the plugin analysis"""
        pass
    
    @abstractmethod
    def get_required_params(self) -> List[str]:
        """List of required parameters for analyze()"""
        pass
    
    @abstractmethod
    def get_optional_params(self) -> Dict[str, Any]:
        """Dict of optional parameters with default values"""
        pass


class PluginRegistry:
    """Registry for managing plugins"""
    
    def __init__(self, verbose: bool = False):
        self._plugins: Dict[str, Plugin] = {}
        self._verbose = verbose
    
    def register(self, plugin: Plugin):
        """Register a plugin"""
        self._plugins[plugin.name] = plugin
        if self._verbose:
            print(f"✓ Registered plugin: {plugin.name}")
    
    def get(self, name: str) -> Optional[Plugin]:
        """Get plugin by name"""
        return self._plugins.get(name)
    
    def list_plugins(self) -> List[Dict[str, str]]:
        """List all available plugins"""
        return [
            {
                "name": p.name,
                "description": p.description,
                "required_params": p.get_required_params(),
                "optional_params": list(p.get_optional_params().keys())
            }
            for p in self._plugins.values()
        ]
    
    def run(self, plugin_name: str, **kwargs) -> PluginResult:
        """Run a plugin with given parameters"""
        plugin = self.get(plugin_name)
        if not plugin:
            return PluginResult(
                plugin_name=plugin_name,
                success=False,
                data={},
                errors=[f"Plugin '{plugin_name}' not found"]
            )
        
        # Validate required parameters
        required = plugin.get_required_params()
        missing = [p for p in required if p not in kwargs]
        if missing:
            return PluginResult(
                plugin_name=plugin_name,
                success=False,
                data={},
                errors=[f"Missing required parameters: {', '.join(missing)}"]
            )
        
        # Add default values for optional parameters
        params = plugin.get_optional_params().copy()
        params.update(kwargs)
        
        return plugin.analyze(**params)


# Global registry instance
registry = PluginRegistry()


def register_plugin(plugin_class):
    """Decorator to auto-register plugins"""
    plugin = plugin_class()
    registry.register(plugin)
    return plugin_class


if __name__ == "__main__":
    print("Plugin System Loaded")
    print("Use registry.list_plugins() to see available plugins")
