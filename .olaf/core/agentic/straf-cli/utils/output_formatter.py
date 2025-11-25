"""
Output Formatter - Pretty printing for CLI output

This module provides formatting utilities for displaying CLI output in a
user-friendly, readable format with colors, tables, and structured layouts.

Key Features:
- Colored output with ANSI codes
- Table formatting
- Progress indicators
- Markdown rendering
- JSON pretty printing
- Box drawing for sections

Usage Examples:
    from utils.output_formatter import OutputFormatter, Color
    
    formatter = OutputFormatter()
    
    # Print colored text
    formatter.print_success("Operation completed!")
    formatter.print_error("Something went wrong")
    formatter.print_warning("This is a warning")
    
    # Print sections
    formatter.print_section("Analysis Results", "This is the content")
    
    # Print tables
    data = [
        {'name': 'Agent 1', 'status': 'active', 'tokens': 1234},
        {'name': 'Agent 2', 'status': 'idle', 'tokens': 567}
    ]
    formatter.print_table(data, headers=['Name', 'Status', 'Tokens'])
    
    # Print progress
    formatter.print_progress("Processing", 75)
    
    # Format JSON
    formatter.print_json({'key': 'value', 'nested': {'data': 123}})

Requirements: 4.5, 4.6
"""

import json
import sys
from typing import Any, Dict, List, Optional, Union
from enum import Enum


class Color(Enum):
    """ANSI color codes for terminal output"""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    
    # Foreground colors
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    
    # Bright foreground colors
    BRIGHT_BLACK = '\033[90m'
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'
    BRIGHT_MAGENTA = '\033[95m'
    BRIGHT_CYAN = '\033[96m'
    BRIGHT_WHITE = '\033[97m'
    
    # Background colors
    BG_BLACK = '\033[40m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'
    BG_WHITE = '\033[47m'


class OutputFormatter:
    """
    Formatter for CLI output with colors, tables, and structured layouts
    """
    
    def __init__(self, use_colors: bool = True, width: int = 80):
        """
        Initialize the output formatter
        
        Args:
            use_colors: Enable colored output (disable for non-TTY or Windows)
            width: Maximum width for output formatting
        """
        self.use_colors = use_colors and sys.stdout.isatty()
        self.width = width
    
    def _colorize(self, text: str, color: Color) -> str:
        """
        Apply color to text
        
        Args:
            text: Text to colorize
            color: Color to apply
            
        Returns:
            Colorized text (or plain text if colors disabled)
        """
        if not self.use_colors:
            return text
        return f"{color.value}{text}{Color.RESET.value}"
    
    def print_success(self, message: str):
        """Print a success message in green"""
        print(self._colorize(f"[OK] {message}", Color.GREEN))
    
    def print_error(self, message: str):
        """Print an error message in red"""
        print(self._colorize(f"[X] {message}", Color.RED), file=sys.stderr)
    
    def print_warning(self, message: str):
        """Print a warning message in yellow"""
        print(self._colorize(f"⚠ {message}", Color.YELLOW))
    
    def print_info(self, message: str):
        """Print an info message in blue"""
        print(self._colorize(f"ℹ {message}", Color.BLUE))
    
    def print_header(self, text: str, level: int = 1):
        """
        Print a header with formatting
        
        Args:
            text: Header text
            level: Header level (1-3)
        """
        if level == 1:
            print("\n" + self._colorize("=" * self.width, Color.BOLD))
            print(self._colorize(text.upper().center(self.width), Color.BOLD))
            print(self._colorize("=" * self.width, Color.BOLD))
        elif level == 2:
            print("\n" + self._colorize(text, Color.BOLD))
            print(self._colorize("-" * len(text), Color.DIM))
        else:
            print("\n" + self._colorize(text, Color.BOLD))
    
    def print_section(self, title: str, content: str, color: Optional[Color] = None):
        """
        Print a titled section with content
        
        Args:
            title: Section title
            content: Section content
            color: Optional color for the title
        """
        title_color = color or Color.CYAN
        print("\n" + self._colorize(f"▶ {title}", title_color))
        print(self._colorize("─" * self.width, Color.DIM))
        print(content)
        print(self._colorize("─" * self.width, Color.DIM))
    
    def print_box(self, content: str, title: Optional[str] = None):
        """
        Print content in a box
        
        Args:
            content: Content to display
            title: Optional box title
        """
        lines = content.split('\n')
        max_len = max(len(line) for line in lines) if lines else 0
        box_width = min(max_len + 4, self.width)
        
        # Top border
        if title:
            title_text = f" {title} "
            padding = box_width - len(title_text) - 2
            left_pad = padding // 2
            right_pad = padding - left_pad
            print(self._colorize(f"┌{'─' * left_pad}{title_text}{'─' * right_pad}┐", Color.BRIGHT_BLUE))
        else:
            print(self._colorize(f"┌{'─' * (box_width - 2)}┐", Color.BRIGHT_BLUE))
        
        # Content
        for line in lines:
            padded_line = line.ljust(box_width - 4)
            print(self._colorize(f"│ {padded_line} │", Color.BRIGHT_BLUE))
        
        # Bottom border
        print(self._colorize(f"└{'─' * (box_width - 2)}┘", Color.BRIGHT_BLUE))
    
    def print_table(
        self,
        data: List[Dict[str, Any]],
        headers: Optional[List[str]] = None,
        align: Optional[Dict[str, str]] = None
    ):
        """
        Print data as a formatted table
        
        Args:
            data: List of dictionaries with table data
            headers: Optional list of column headers (uses dict keys if not provided)
            align: Optional alignment per column ('left', 'right', 'center')
        """
        if not data:
            print(self._colorize("(empty table)", Color.DIM))
            return
        
        # Determine headers
        if headers is None:
            headers = list(data[0].keys())
        
        # Calculate column widths
        col_widths = {}
        for header in headers:
            col_widths[header] = len(str(header))
            for row in data:
                value = str(row.get(header, ''))
                col_widths[header] = max(col_widths[header], len(value))
        
        # Default alignment
        if align is None:
            align = {h: 'left' for h in headers}
        
        # Print header
        header_parts = []
        for header in headers:
            width = col_widths[header]
            header_parts.append(str(header).ljust(width))
        
        header_line = " │ ".join(header_parts)
        print(self._colorize(f"│ {header_line} │", Color.BOLD))
        
        # Print separator
        sep_parts = []
        for header in headers:
            sep_parts.append("─" * col_widths[header])
        sep_line = "─┼─".join(sep_parts)
        print(self._colorize(f"├─{sep_line}─┤", Color.DIM))
        
        # Print rows
        for row in data:
            row_parts = []
            for header in headers:
                value = str(row.get(header, ''))
                width = col_widths[header]
                alignment = align.get(header, 'left')
                
                if alignment == 'right':
                    formatted = value.rjust(width)
                elif alignment == 'center':
                    formatted = value.center(width)
                else:
                    formatted = value.ljust(width)
                
                row_parts.append(formatted)
            
            row_line = " │ ".join(row_parts)
            print(f"│ {row_line} │")
        
        # Print bottom border
        bottom_parts = []
        for header in headers:
            bottom_parts.append("─" * col_widths[header])
        bottom_line = "─┴─".join(bottom_parts)
        print(self._colorize(f"└─{bottom_line}─┘", Color.DIM))
    
    def print_list(self, items: List[str], bullet: str = "*"):
        """
        Print a bulleted list
        
        Args:
            items: List of items to print
            bullet: Bullet character
        """
        for item in items:
            print(f"  {self._colorize(bullet, Color.CYAN)} {item}")
    
    def print_progress(self, label: str, percentage: float, width: int = 40):
        """
        Print a progress bar
        
        Args:
            label: Progress label
            percentage: Progress percentage (0-100)
            width: Width of the progress bar
        """
        filled = int(width * percentage / 100)
        bar = "█" * filled + "░" * (width - filled)
        
        color = Color.GREEN if percentage >= 100 else Color.YELLOW if percentage >= 50 else Color.RED
        
        print(f"{label}: {self._colorize(bar, color)} {percentage:.1f}%")
    
    def print_json(self, data: Any, indent: int = 2):
        """
        Print JSON data with syntax highlighting
        
        Args:
            data: Data to print as JSON
            indent: Indentation level
        """
        json_str = json.dumps(data, indent=indent, ensure_ascii=False)
        
        if self.use_colors:
            # Simple syntax highlighting
            lines = json_str.split('\n')
            for line in lines:
                if ':' in line:
                    key_part, value_part = line.split(':', 1)
                    key_colored = self._colorize(key_part, Color.CYAN)
                    print(f"{key_colored}:{value_part}")
                else:
                    print(line)
        else:
            print(json_str)
    
    def print_key_value(self, key: str, value: Any, indent: int = 0):
        """
        Print a key-value pair
        
        Args:
            key: Key name
            value: Value to display
            indent: Indentation level
        """
        indent_str = "  " * indent
        key_colored = self._colorize(f"{key}:", Color.CYAN)
        print(f"{indent_str}{key_colored} {value}")
    
    def print_divider(self, char: str = "─", color: Optional[Color] = None):
        """
        Print a horizontal divider
        
        Args:
            char: Character to use for divider
            color: Optional color
        """
        divider = char * self.width
        if color:
            divider = self._colorize(divider, color)
        print(divider)
    
    def format_duration(self, seconds: float) -> str:
        """
        Format duration in human-readable format
        
        Args:
            seconds: Duration in seconds
            
        Returns:
            Formatted duration string
        """
        if seconds < 1:
            return f"{seconds * 1000:.0f}ms"
        elif seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}m {secs}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}h {minutes}m"
    
    def format_bytes(self, bytes_count: int) -> str:
        """
        Format byte count in human-readable format
        
        Args:
            bytes_count: Number of bytes
            
        Returns:
            Formatted byte string
        """
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_count < 1024.0:
                return f"{bytes_count:.1f} {unit}"
            bytes_count /= 1024.0
        return f"{bytes_count:.1f} PB"
    
    def format_number(self, number: Union[int, float]) -> str:
        """
        Format number with thousands separators
        
        Args:
            number: Number to format
            
        Returns:
            Formatted number string
        """
        if isinstance(number, float):
            return f"{number:,.2f}"
        return f"{number:,}"
