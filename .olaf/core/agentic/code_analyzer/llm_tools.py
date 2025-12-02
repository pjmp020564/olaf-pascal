#!/usr/bin/env python3
"""
LLM Tool System for Refactoring

Provides tools that the LLM can call during refactoring:
- read_file: Read any file from the codebase
- list_files: List files in a directory
- search_code: Search for code patterns
- get_tree_sitter_ast: Get parsed AST for a file
- get_imports: Extract imports from a file
- run_build: Test if code compiles
"""

import json
import subprocess
from pathlib import Path
from typing import Dict, Any, List
import os


class RefactoringTools:
    """Tools available to LLM during refactoring"""
    
    def __init__(self, workspace_root: str):
        self.workspace_root = Path(workspace_root)
    
    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """Return tool definitions in Claude's format"""
        return [
            {
                "name": "read_file",
                "description": "Read the complete contents of a file from the workspace",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "Relative path from workspace root, e.g. 'src/services/installationManager.ts'"
                        }
                    },
                    "required": ["file_path"]
                }
            },
            {
                "name": "list_files",
                "description": "List all files in a directory (recursively or not)",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "directory": {
                            "type": "string",
                            "description": "Directory path relative to workspace root"
                        },
                        "pattern": {
                            "type": "string",
                            "description": "File pattern to match, e.g. '*.ts' or '**/*.java'"
                        },
                        "recursive": {
                            "type": "boolean",
                            "description": "Whether to search recursively",
                            "default": True
                        }
                    },
                    "required": ["directory"]
                }
            },
            {
                "name": "search_code",
                "description": "Search for code patterns using grep",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "pattern": {
                            "type": "string",
                            "description": "Search pattern (can be regex)"
                        },
                        "file_pattern": {
                            "type": "string",
                            "description": "File pattern to search in, e.g. '*.ts'"
                        },
                        "is_regex": {
                            "type": "boolean",
                            "description": "Whether pattern is a regex",
                            "default": False
                        }
                    },
                    "required": ["pattern"]
                }
            },
            {
                "name": "get_tree_sitter_structure",
                "description": "Get parsed class/function structure using tree-sitter for TypeScript/JavaScript files",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "Path to TypeScript/JavaScript file"
                        }
                    },
                    "required": ["file_path"]
                }
            },
            {
                "name": "get_imports",
                "description": "Extract all import statements from a file",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "Path to source file"
                        }
                    },
                    "required": ["file_path"]
                }
            },
            {
                "name": "test_compilation",
                "description": "Test if the code compiles (runs build command)",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "language": {
                            "type": "string",
                            "description": "Language: typescript, java, go, python, etc."
                        }
                    },
                    "required": ["language"]
                }
            }
        ]
    
    def execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool and return results"""
        try:
            if tool_name == "read_file":
                return self.read_file(tool_input["file_path"])
            elif tool_name == "list_files":
                return self.list_files(
                    tool_input["directory"],
                    tool_input.get("pattern", "*"),
                    tool_input.get("recursive", True)
                )
            elif tool_name == "search_code":
                return self.search_code(
                    tool_input["pattern"],
                    tool_input.get("file_pattern", "*"),
                    tool_input.get("is_regex", False)
                )
            elif tool_name == "get_tree_sitter_structure":
                return self.get_tree_sitter_structure(tool_input["file_path"])
            elif tool_name == "get_imports":
                return self.get_imports(tool_input["file_path"])
            elif tool_name == "test_compilation":
                return self.test_compilation(tool_input["language"])
            else:
                return {"error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            return {"error": str(e)}
    
    def read_file(self, file_path: str) -> Dict[str, Any]:
        """Read file contents"""
        full_path = self.workspace_root / file_path
        if not full_path.exists():
            return {"error": f"File not found: {file_path}"}
        
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return {
                "file_path": file_path,
                "content": content,
                "lines": len(content.split('\n'))
            }
        except Exception as e:
            return {"error": str(e)}
    
    def list_files(self, directory: str, pattern: str = "*", recursive: bool = True) -> Dict[str, Any]:
        """List files in directory"""
        dir_path = self.workspace_root / directory
        if not dir_path.exists():
            return {"error": f"Directory not found: {directory}"}
        
        try:
            if recursive:
                files = list(dir_path.rglob(pattern))
            else:
                files = list(dir_path.glob(pattern))
            
            file_list = [str(f.relative_to(self.workspace_root)) for f in files if f.is_file()]
            return {
                "directory": directory,
                "pattern": pattern,
                "files": file_list,
                "count": len(file_list)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def search_code(self, pattern: str, file_pattern: str = "*", is_regex: bool = False) -> Dict[str, Any]:
        """Search for code patterns"""
        try:
            cmd = ["grep", "-r"]
            if not is_regex:
                cmd.append("-F")  # Fixed string
            cmd.extend(["-n", pattern])  # -n for line numbers
            cmd.append("--include=" + file_pattern)
            cmd.append(str(self.workspace_root))
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            matches = []
            for line in result.stdout.split('\n'):
                if line:
                    parts = line.split(':', 2)
                    if len(parts) >= 3:
                        matches.append({
                            "file": parts[0].replace(str(self.workspace_root) + '/', ''),
                            "line": parts[1],
                            "content": parts[2]
                        })
            
            return {
                "pattern": pattern,
                "matches": matches,
                "count": len(matches)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def get_tree_sitter_structure(self, file_path: str) -> Dict[str, Any]:
        """Get parsed structure using tree-sitter"""
        full_path = self.workspace_root / file_path
        if not full_path.exists():
            return {"error": f"File not found: {file_path}"}
        
        try:
            # Use the typescript_class_analyzer
            from typescript_class_analyzer import TypeScriptClassAnalyzer
            analyzer = TypeScriptClassAnalyzer(str(full_path))
            return analyzer.analyze()
        except Exception as e:
            return {"error": str(e)}
    
    def get_imports(self, file_path: str) -> Dict[str, Any]:
        """Extract imports from file"""
        full_path = self.workspace_root / file_path
        if not full_path.exists():
            return {"error": f"File not found: {file_path}"}
        
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            imports = []
            for line in content.split('\n'):
                line = line.strip()
                if line.startswith('import ') or line.startswith('from '):
                    imports.append(line)
            
            return {
                "file_path": file_path,
                "imports": imports,
                "count": len(imports)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def test_compilation(self, language: str) -> Dict[str, Any]:
        """Test if code compiles"""
        try:
            from build_runner import BuildRunner
            runner = BuildRunner(language, str(self.workspace_root))
            result = runner.run_build()
            return {
                "success": result['success'],
                "output": result.get('output', '')[:1000],  # Truncate
                "errors": result.get('errors', [])[:10]  # First 10 errors
            }
        except Exception as e:
            return {"error": str(e)}


if __name__ == "__main__":
    # Example usage
    tools = RefactoringTools("/mnt/c/Users/ppaccaud/coderepos/genai.olaf/vscode-extension")
    
    print("Available Tools:")
    print("="*80)
    for tool in tools.get_tool_definitions():
        print(f"\n{tool['name']}: {tool['description']}")
    
    print("\n\nExample: List TypeScript files")
    print("="*80)
    result = tools.execute_tool("list_files", {
        "directory": "src/services",
        "pattern": "*.ts",
        "recursive": False
    })
    print(json.dumps(result, indent=2))
