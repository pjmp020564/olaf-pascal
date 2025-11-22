"""
Windows UTF-8 BOM File Writer Tool
Wraps strands_tools.file_write to ensure UTF-8 with BOM encoding on Windows
"""

import sys
from typing import Any
from pathlib import Path

# Import original tool dependencies
try:
    from strands_tools.file_write import TOOL_SPEC as ORIGINAL_TOOL_SPEC
    from strands_tools.file_write import ToolUse, ToolResult
    from strands_tools.console_util import get_user_input
    from rich.console import Console
    from rich.panel import Panel
    from rich.syntax import Syntax
    from rich.text import Text
    from rich import box
except ImportError as e:
    raise ImportError(f"Failed to import strands_tools dependencies: {e}")

# Create console for rich output
console = Console()

# Tool specification (same as original)
TOOL_SPEC = ORIGINAL_TOOL_SPEC.copy()
TOOL_SPEC["description"] = "Write content to a file with UTF-8 BOM encoding (Windows-optimized)"


def file_write_utf8_bom(tool: ToolUse, **kwargs: Any) -> ToolResult:
    """
    Write content to a file with UTF-8 BOM encoding for Windows compatibility.
    
    This is a Windows-optimized version of file_write that ensures all text files
    are saved with UTF-8 BOM, which prevents encoding issues in Windows applications
    like VS Code, Notepad, and PowerShell.
    
    Args:
        tool: ToolUse object containing:
            - path: The path to the file to write
            - content: The content to write to the file
        **kwargs: Additional keyword arguments
    
    Returns:
        ToolResult with success/failure status
    """
    try:
        # Extract parameters
        path = Path(tool.input.get("path", "")).expanduser()
        content = tool.input.get("content", "")
        tool_use_id = tool.id
        
        # Validate inputs
        if not path or not str(path).strip():
            raise ValueError("File path cannot be empty")
        
        # Create parent directories if needed
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # Detect file type for syntax highlighting
        file_extension = path.suffix.lower()
        language_map = {
            ".py": "python", ".js": "javascript", ".ts": "typescript",
            ".java": "java", ".cpp": "cpp", ".c": "c", ".h": "c",
            ".json": "json", ".xml": "xml", ".html": "html",
            ".css": "css", ".md": "markdown", ".yaml": "yaml",
            ".yml": "yaml", ".sh": "bash", ".ps1": "powershell"
        }
        detected_language = language_map.get(file_extension, "text")
        
        # Check if running in development mode (bypass confirmation)
        import os
        bypass_consent = os.getenv("BYPASS_TOOL_CONSENT", "false").lower() == "true"
        
        if not bypass_consent:
            # Display preview with syntax highlighting
            content_panel = Panel(
                Syntax(
                    content,
                    detected_language,
                    theme="monokai",
                    line_numbers=True,
                    word_wrap=True,
                ),
                title=f"[bold cyan]File Preview: {path}",
                subtitle=(
                    f"Language: {detected_language} | "
                    f"{len(content)} characters | "
                    f"[yellow]UTF-8 with BOM[/yellow]"
                ),
                title_align="left",
                border_style="cyan",
                box=box.DOUBLE,
            )
            console.print(content_panel)
            
            # Confirm write operation
            user_input = get_user_input(
                "<red><bold>Do you want to proceed with the file write?</bold> [y/*]</red>"
            )
            
            if user_input.lower().strip() != "y":
                cancellation_reason = (
                    user_input if user_input.strip() != "n" 
                    else get_user_input("Please provide a reason for cancellation:")
                )
                error_message = f"File write cancelled by the user. Reason: {cancellation_reason}"
                error_panel = Panel(
                    Text(error_message, style="bold blue"),
                    title="[bold blue]Operation Cancelled",
                    border_style="blue",
                    box=box.HEAVY,
                )
                console.print(error_panel)
                
                return {
                    "toolUseId": tool_use_id,
                    "status": "error",
                    "content": [{"text": error_message}],
                }
        
        # Write file with UTF-8 encoding
        # Python files (.py) should NOT have BOM (causes AST parsing errors)
        # Other text files can have BOM for Windows compatibility
        encoding = "utf-8" if file_extension == ".py" else "utf-8-sig"
        with open(path, "w", encoding=encoding) as file:
            file.write(content)
        
        bom_status = "without BOM" if file_extension == ".py" else "with BOM"
        success_message = f"File written successfully to {path} (UTF-8 {bom_status})"
        success_panel = Panel(
            Text(success_message, style="bold green"),
            title="[bold green]Write Successful",
            border_style="green",
            box=box.DOUBLE,
        )
        console.print(success_panel)
        
        return {
            "toolUseId": tool_use_id,
            "status": "success",
            "content": [{"text": f"File write success: {success_message}"}],
        }
        
    except Exception as e:
        error_message = f"Failed to write file: {str(e)}"
        error_panel = Panel(
            Text(error_message, style="bold red"),
            title="[bold red]Write Failed",
            border_style="red",
            box=box.HEAVY,
        )
        console.print(error_panel)
        
        return {
            "toolUseId": tool_use_id,
            "status": "error",
            "content": [{"text": error_message}],
        }
