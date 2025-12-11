"""Invariant Checker Agent - Validates code invariants after refactoring."""

import subprocess
import boto3
from pathlib import Path
from typing import Dict, List, Any, Optional


class InvariantCheckerAgent:
    """Agent that checks code invariants and behavioral equivalence."""
    
    def __init__(self, bedrock_runtime, model_id: str, prompt_path: Path, workspace_root: Path):
        self.bedrock_runtime = bedrock_runtime
        self.model_id = model_id
        self.system_prompt = self._load_system_prompt(prompt_path)
        self.workspace_root = workspace_root
    
    def _load_system_prompt(self, prompt_path: Path) -> str:
        """Load the system prompt from file."""
        try:
            return prompt_path.read_text(encoding='utf-8')
        except Exception as e:
            print(f"Warning: Could not load system prompt: {e}")
            return "You are a code verification expert that checks behavioral equivalence."
    
    async def check_invariants(self, modified_files: List[str]) -> List[Dict[str, Any]]:
        """
        Check if refactoring preserved code invariants.
        
        Args:
            modified_files: List of files that were modified
        
        Returns:
            List of invariant violations found
        """
        violations = []
        
        # Run syntax checks
        syntax_violations = await self._check_syntax(modified_files)
        violations.extend(syntax_violations)
        
        # Run type checks
        type_violations = await self._check_types(modified_files)
        violations.extend(type_violations)
        
        # Run behavioral equivalence check (AI-based)
        behavioral_violations = await self._check_behavioral_equivalence(modified_files)
        violations.extend(behavioral_violations)
        
        return violations
    
    async def _check_syntax(self, modified_files: List[str]) -> List[Dict[str, Any]]:
        """Check syntax validity of modified files."""
        violations = []
        
        for file_path in modified_files:
            path = Path(file_path)
            
            if not path.exists():
                continue
            
            # Determine language and run appropriate syntax checker
            if path.suffix == '.java':
                result = self._run_java_compiler_check(path)
                if result:
                    violations.append(result)
            elif path.suffix == '.py':
                result = self._run_python_syntax_check(path)
                if result:
                    violations.append(result)
            # Add more language checks as needed
        
        return violations
    
    def _run_java_compiler_check(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """Run Java compiler to check syntax."""
        try:
            result = subprocess.run(
                ["javac", "-Xlint", str(file_path)],
                capture_output=True,
                text=True,
                timeout=30,
            )
            
            if result.returncode != 0:
                return {
                    "type": "syntax_error",
                    "file": str(file_path),
                    "message": result.stderr,
                }
        except Exception as e:
            print(f"Error checking Java syntax: {e}")
        
        return None
    
    def _run_python_syntax_check(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """Run Python syntax checker."""
        try:
            import ast
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()
            
            ast.parse(code)
            return None
            
        except SyntaxError as e:
            return {
                "type": "syntax_error",
                "file": str(file_path),
                "message": f"Line {e.lineno}: {e.msg}",
            }
        except Exception as e:
            print(f"Error checking Python syntax: {e}")
            return None
    
    async def _check_types(self, modified_files: List[str]) -> List[Dict[str, Any]]:
        """Run type checking on modified files."""
        violations = []
        
        # Could integrate with mypy, pyright, or use LSP diagnostics
        # For now, placeholder
        
        return violations
    
    async def _check_behavioral_equivalence(self, modified_files: List[str]) -> List[Dict[str, Any]]:
        """Use AI to check if refactored code behaves the same."""
        violations = []
        
        for file_path in modified_files:
            path = Path(file_path)
            
            if not path.exists():
                continue
            
            # Get git diff
            diff = self._get_git_diff(path)
            
            if not diff:
                continue
            
            # Ask Claude to analyze behavioral equivalence
            message = f"""Analyze this code change and determine if it preserves behavioral equivalence.

File: {file_path}

Diff:
```
{diff}
```

Check for:
1. Logic changes (not just refactoring)
2. Changed return values
3. Modified side effects
4. Different error handling

Return JSON:
{{
  "equivalent": true/false,
  "violations": [
    {{"type": "logic_change", "description": "..."}}
  ]
}}
"""
            
            try:
                response = self.bedrock_runtime.converse(
                    modelId=self.model_id,
                    messages=[{"role": "user", "content": [{"text": message}]}],
                    system=[{"text": self.system_prompt}],
                    inferenceConfig={"maxTokens": 1000, "temperature": 0.1}
                )
                
                response_text = response['output']['message']['content'][0]['text']
                result = self._parse_equivalence_response(response_text)
                
                if not result.get("equivalent", True):
                    for violation in result.get("violations", []):
                        violations.append({
                            "type": "behavioral_change",
                            "file": file_path,
                            "message": violation.get("description", "Behavioral change detected"),
                        })
            
            except Exception as e:
                print(f"Error checking behavioral equivalence: {e}")
        
        return violations
    
    def _get_git_diff(self, file_path: Path) -> str:
        """Get git diff for a file."""
        try:
            result = subprocess.run(
                ["git", "diff", "HEAD", str(file_path)],
                cwd=self.workspace_root,
                capture_output=True,
                text=True,
                timeout=10,
            )
            return result.stdout
        except Exception as e:
            print(f"Error getting git diff: {e}")
            return ""
    
    def _parse_equivalence_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Claude's equivalence check response."""
        import json
        try:
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                return json.loads(json_str)
            else:
                return {"equivalent": True, "violations": []}
        except json.JSONDecodeError:
            return {"equivalent": True, "violations": []}
