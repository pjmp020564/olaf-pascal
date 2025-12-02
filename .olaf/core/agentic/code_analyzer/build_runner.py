#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Universal Build Runner - Used by Step 6

Language-agnostic build system that detects language and runs appropriate build commands.
"""

import subprocess
import sys
from pathlib import Path

# Ensure UTF-8 output on Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


class BuildRunner:
    """Language-agnostic build runner."""
    
    def __init__(self, language, source_dir):
        self.language = language.lower()
        self.source_dir = Path(source_dir)
        # For certain languages, we need to find the project root
        self.build_dir = self._find_project_root()
    
    def _find_project_root(self):
        """Find the project root directory based on language-specific markers."""
        current_dir = self.source_dir
        
        # Project root markers by language
        markers = {
            'typescript': ['package.json', 'tsconfig.json'],
            'javascript': ['package.json'],
            'java': ['pom.xml', 'build.gradle', 'build.gradle.kts'],
            'python': ['setup.py', 'pyproject.toml', 'requirements.txt'],
            'rust': ['Cargo.toml'],
            'csharp': ['*.csproj', '*.sln'],
            'go': ['go.mod'],
        }
        
        lang_markers = markers.get(self.language, [])
        
        # Walk up the directory tree looking for project markers
        for _ in range(10):  # Limit search depth
            if not current_dir or current_dir == current_dir.parent:
                break
            
            # Check for any marker file
            for marker in lang_markers:
                if '*' in marker:
                    # Glob pattern
                    if list(current_dir.glob(marker)):
                        return current_dir
                else:
                    # Exact file name
                    if (current_dir / marker).exists():
                        return current_dir
            
            current_dir = current_dir.parent
        
        # If no project root found, use source directory
        return self.source_dir
        
    def detect_build_command(self):
        """Detect the appropriate build command for the language."""
        commands = {
            'go': {
                'cmd': ['go', 'build', './...'],
                'name': 'Go Build',
                'check_cmd': ['go', 'vet', './...']
            },
            'python': {
                'cmd': ['python', '-m', 'py_compile'],
                'name': 'Python Compile Check',
                'check_cmd': ['python', '-m', 'flake8', '.']
            },
            'java': {
                'cmd': ['mvn', 'compile'],
                'name': 'Maven Compile',
                'alt_cmd': ['gradle', 'build', '-x', 'test']
            },
            'javascript': {
                'cmd': ['npm', 'run', 'build'],
                'name': 'NPM Build',
                'alt_cmd': ['npx', 'tsc', '--noEmit'],
                'check_cmd': ['npm', 'run', 'lint']
            },
            'typescript': {
                'cmd': ['npm', 'run', 'compile'],
                'name': 'TypeScript/Webpack Compile',
                'alt_cmd': ['npx', 'tsc', '--noEmit'],
                'alt_cmd2': ['npm', 'run', 'build']
            },
            'rust': {
                'cmd': ['cargo', 'build'],
                'name': 'Cargo Build',
                'check_cmd': ['cargo', 'check']
            },
            'csharp': {
                'cmd': ['dotnet', 'build'],
                'name': 'Dotnet Build'
            },
            'ruby': {
                'cmd': ['ruby', '-c'],
                'name': 'Ruby Syntax Check'
            },
            'php': {
                'cmd': ['php', '-l'],
                'name': 'PHP Lint'
            },
            'c': {
                'cmd': ['make'],
                'name': 'Make',
                'alt_cmd': ['gcc', '-c']
            },
            'cpp': {
                'cmd': ['make'],
                'name': 'Make',
                'alt_cmd': ['g++', '-c']
            }
        }
        
        return commands.get(self.language, {
            'cmd': ['echo', f'No build command configured for {self.language}'],
            'name': 'Unknown'
        })
    
    def run_build(self):
        """
        Run build and capture errors.
        Returns dict with: success, errors, type, output
        """
        build_config = self.detect_build_command()

        # Resolve npm/npx on Windows
        def _map_win_cmd(cmd:list[str]) -> list[str]:
            if sys.platform == 'win32' and cmd:
                first = cmd[0].lower()
                if first == 'npm':
                    return ['npm.cmd'] + cmd[1:]
                if first == 'npx':
                    return ['npx.cmd'] + cmd[1:]
            return cmd

        # Auto-install dependencies for JS/TS projects if needed
        try:
            if self.language in ("javascript", "typescript"):
                pkg = self.build_dir / "package.json"
                node_modules = self.build_dir / "node_modules"
                if pkg.exists() and not node_modules.exists():
                    print("🧩 node_modules not found - running 'npm ci' to install dependencies...")
                    prep = subprocess.run(
                        _map_win_cmd(["npm", "ci"]),
                        cwd=self.build_dir,
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=600,
                    )
                    if prep.returncode != 0:
                        print("❌ Dependency installation failed (npm ci)")
                        return {
                            "success": False,
                            "errors": [prep.stderr or prep.stdout or "npm ci failed"],
                            "type": "deps",
                            "output": (prep.stdout or "") + "\n" + (prep.stderr or ""),
                        }
                    else:
                        print("✅ Dependencies installed")
        except FileNotFoundError:
            # npm not found
            return {
                "success": False,
                "errors": ["npm not found - install Node.js/npm or run build manually"],
                "type": "deps",
                "output": "",
            }

        print(f"\n{'='*80}")
        print(f"Running {build_config['name']}...")
        print(f"Command: {' '.join(build_config['cmd'])}")
        print(f"Working Directory: {self.build_dir}")
        print(f"{'='*80}\n")
        
        # Try main command
        result = self._run_command(_map_win_cmd(build_config['cmd']))
        
        # If main command fails and there's an alternative, try it
        if result['returncode'] != 0 and 'alt_cmd' in build_config:
            print(f"\n⚠️  Main command failed, trying alternative: {' '.join(build_config['alt_cmd'])}")
            result = self._run_command(_map_win_cmd(build_config['alt_cmd']))
        
        # If still failing and there's a second alternative, try it
        if result['returncode'] != 0 and 'alt_cmd2' in build_config:
            print(f"\n⚠️  Alternative failed, trying second alternative: {' '.join(build_config['alt_cmd2'])}")
            result = self._run_command(_map_win_cmd(build_config['alt_cmd2']))
        
        # Check if build succeeded
        if result['returncode'] == 0:
            print("✅ Build succeeded!")
            return {
                "success": True,
                "errors": [],
                "type": "success",
                "output": result['stdout']
            }
        else:
            # Build failed - extract errors
            stderr = result['stderr'].strip()
            stdout = result['stdout'].strip()
            error_output = stderr if stderr else stdout
            
            print(f"❌ Build failed")
            print(f"\nFirst 500 chars of error:")
            print(error_output[:500])
            
            return {
                "success": False,
                "errors": [error_output] if error_output else ["Build failed with no output"],
                "type": "build",
                "output": result['stdout'] + '\n' + result['stderr']
            }
    
    def _run_command(self, cmd):
        """Run a command and capture output."""
        try:
            # Language-specific handling
            if self.language == 'python' and 'py_compile' in ' '.join(cmd):
                # For Python, compile all .py files
                return self._compile_python_files()
            elif self.language == 'ruby' and '-c' in cmd:
                # For Ruby, check all .rb files
                return self._check_ruby_files()
            elif self.language == 'php' and '-l' in cmd:
                # For PHP, lint all .php files
                return self._lint_php_files()
            
            # Standard command execution
            result = subprocess.run(
                cmd,
                cwd=self.build_dir,  # Use build_dir (project root) not source_dir
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                timeout=300  # 5 minute timeout
            )
            return {
                'returncode': result.returncode,
                'stdout': result.stdout,
                'stderr': result.stderr
            }
            
        except subprocess.TimeoutExpired:
            return {
                'returncode': -1,
                'stdout': '',
                'stderr': 'Build timed out (5 minutes)'
            }
        except FileNotFoundError:
            return {
                'returncode': -1,
                'stdout': '',
                'stderr': f'Command not found: {cmd[0]}'
            }
        except Exception as e:
            return {
                'returncode': -1,
                'stdout': '',
                'stderr': str(e)
            }
    
    def _compile_python_files(self):
        """Compile all Python files."""
        py_files = list(self.source_dir.glob("*.py"))
        py_files.extend(self.source_dir.glob("**/*.py"))
        
        errors = []
        for py_file in py_files:
            result = subprocess.run(
                ['python', '-m', 'py_compile', str(py_file)],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            if result.returncode != 0:
                errors.append(f"{py_file}: {result.stderr}")
        
        if errors:
            return {
                'returncode': 1,
                'stdout': '',
                'stderr': '\n'.join(errors)
            }
        return {
            'returncode': 0,
            'stdout': f'Compiled {len(py_files)} Python files successfully',
            'stderr': ''
        }
    
    def _check_ruby_files(self):
        """Check syntax of all Ruby files."""
        rb_files = list(self.source_dir.glob("*.rb"))
        rb_files.extend(self.source_dir.glob("**/*.rb"))
        
        errors = []
        for rb_file in rb_files:
            result = subprocess.run(
                ['ruby', '-c', str(rb_file)],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            if result.returncode != 0:
                errors.append(f"{rb_file}: {result.stderr}")
        
        if errors:
            return {
                'returncode': 1,
                'stdout': '',
                'stderr': '\n'.join(errors)
            }
        return {
            'returncode': 0,
            'stdout': f'Checked {len(rb_files)} Ruby files successfully',
            'stderr': ''
        }
    
    def _lint_php_files(self):
        """Lint all PHP files."""
        php_files = list(self.source_dir.glob("*.php"))
        php_files.extend(self.source_dir.glob("**/*.php"))
        
        errors = []
        for php_file in php_files:
            result = subprocess.run(
                ['php', '-l', str(php_file)],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            if result.returncode != 0:
                errors.append(f"{php_file}: {result.stderr}")
        
        if errors:
            return {
                'returncode': 1,
                'stdout': '',
                'stderr': '\n'.join(errors)
            }
        return {
            'returncode': 0,
            'stdout': f'Linted {len(php_files)} PHP files successfully',
            'stderr': ''
        }


if __name__ == "__main__":
    # For testing
    import sys
    if len(sys.argv) < 3:
        print("Usage: python build_runner.py <language> <source_dir>")
        sys.exit(1)
    
    language = sys.argv[1]
    source_dir = sys.argv[2]
    
    runner = BuildRunner(language, source_dir)
    result = runner.run_build()
    
    print("\nResult:", result)
    sys.exit(0 if result['success'] else 1)
