"""
Language-specific dependency extractors
"""

from .base_extractor import BaseExtractor
from .go_extractor import GoExtractor
from .python_extractor import PythonExtractor
from .javascript_extractor import JavaScriptExtractor

__all__ = ['BaseExtractor', 'GoExtractor', 'PythonExtractor', 'JavaScriptExtractor']
