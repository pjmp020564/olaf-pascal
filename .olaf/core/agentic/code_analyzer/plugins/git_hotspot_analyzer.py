"""
Git Hotspot Analyzer Plugin

Identifies files that are frequently modified (hotspots) by analyzing git history.
Filters by:
- Modification frequency (3+ times in last 6 months)
- File size (300-5000 lines of code)

These files are prime candidates for refactoring.
"""

from typing import Dict, Any, List
from pathlib import Path
import subprocess
from datetime import datetime, timedelta
import json
import sys

from plugin_system import Plugin, PluginResult, register_plugin


@register_plugin
class GitHotspotAnalyzer(Plugin):
    
    @property
    def name(self) -> str:
        return "git-hotspot-analyzer"
    
    @property
    def description(self) -> str:
        return "Identifies frequently modified files from git history (refactoring candidates)"
    
    def get_required_params(self) -> List[str]:
        return ["repo_path"]
    
    def get_optional_params(self) -> Dict[str, Any]:
        return {
            "branch": "main",
            "months_back": 6,
            "min_modifications": 3,
            "min_loc": 300,
            "max_loc": 5000,
            "file_extensions": [".go", ".py", ".js", ".ts", ".java"]
        }
    
    def analyze(self, repo_path: str, branch: str = "main", months_back: int = 6,
                min_modifications: int = 3, min_loc: int = 300, max_loc: int = 5000,
                file_extensions: List[str] = None) -> PluginResult:
        
        try:
            if file_extensions is None:
                file_extensions = [".go", ".py", ".js", ".ts", ".java"]
            
            # First, prefer the unified olaf-hotspotizer script
            hotspots = self._analyze_with_hotspotizer(
                repo_path, months_back, file_extensions
            )

            # If hotspotizer did not return anything, fall back to git history
            if not hotspots:
                # Calculate date range
                since_date = datetime.now() - timedelta(days=months_back * 30)
                since_str = since_date.strftime("%Y-%m-%d")

                # Get git log for file modifications
                hotspots = self._analyze_git_history(
                    repo_path, branch, since_str, file_extensions
                )
            else:
                # When using hotspotizer, synthesize since_str for reporting
                since_date = datetime.now() - timedelta(days=months_back * 30)
                since_str = since_date.strftime("%Y-%m-%d")
            
            # Filter by modification count
            hotspots = [h for h in hotspots if h['modifications'] >= min_modifications]
            
            # Get LOC for each file and filter by size
            hotspots_with_loc = []
            for hotspot in hotspots:
                file_path = Path(repo_path) / hotspot['file']
                if file_path.exists():
                    loc = self._count_lines_of_code(file_path)
                    if min_loc <= loc <= max_loc:
                        hotspot['loc'] = loc
                        hotspots_with_loc.append(hotspot)
            
            # Sort by modification frequency (most modified first)
            hotspots_with_loc.sort(key=lambda x: x['modifications'], reverse=True)
            
            results = {
                "repo_path": repo_path,
                "branch": branch,
                "analysis_period": f"Last {months_back} months (since {since_str})",
                "total_hotspots": len(hotspots_with_loc),
                "hotspots": hotspots_with_loc,
                "filters": {
                    "min_modifications": min_modifications,
                    "min_loc": min_loc,
                    "max_loc": max_loc,
                    "file_extensions": file_extensions
                }
            }
            
            warnings = []
            if not hotspots_with_loc:
                warnings.append(f"No files found matching criteria (>={min_modifications} mods, {min_loc}-{max_loc} LOC)")
            
            return PluginResult(
                plugin_name=self.name,
                success=True,
                data=results,
                warnings=warnings
            )
            
        except subprocess.CalledProcessError as e:
            stderr_msg = e.stderr
            if isinstance(stderr_msg, bytes):
                stderr_msg = stderr_msg.decode('utf-8', errors='replace')
            return PluginResult(
                plugin_name=self.name,
                success=False,
                data={},
                errors=[f"Git command failed: {stderr_msg if stderr_msg else str(e)}"]
            )
        except Exception as e:
            return PluginResult(
                plugin_name=self.name,
                success=False,
                data={},
                errors=[f"Analysis failed: {str(e)}"]
            )

    def _analyze_with_hotspotizer(
        self, repo_path: str, months_back: int, file_extensions: List[str]
    ) -> List[Dict[str, Any]]:
        """Try to use .olaf/core/scripts/olaf-hotspotizer/olaf-hotspotizer.py to get hotspots.

        Returns a list of dicts with at least 'file' and 'modifications' keys.
        If anything fails, returns an empty list so callers can fall back.
        """

        try:
            cmd = [
                sys.executable,
                ".olaf/core/scripts/olaf-hotspotizer/olaf-hotspotizer.py",
                "--repo-path",
                repo_path,
                "--months-back",
                str(months_back),
                "--top",
                "200",
                "--output-json",
                ".olaf/work/analysis/hotspots.json",
            ]
            subprocess.run(
                cmd,
                cwd=repo_path,
                check=True,
                capture_output=True,
                text=True,
            )
            hotspots_path = Path(repo_path) / ".olaf" / "work" / "analysis" / "hotspots.json"
            if not hotspots_path.is_file():
                return []

            try:
                data = json.loads(hotspots_path.read_text(encoding="utf-8"))
            except Exception:
                return []

            # Normalize items list from either list or {files: [...]} shape
            if isinstance(data, list):
                source_items = data
            elif isinstance(data, dict) and "files" in data:
                source_items = data["files"]
            else:
                source_items = []

            allowed_exts = set(file_extensions or [])
            hotspots: List[Dict[str, Any]] = []
            for item in source_items:
                file_path = item.get("file") or item.get("file_path")
                if not file_path:
                    continue
                if allowed_exts and Path(file_path).suffix not in allowed_exts:
                    continue
                mods = int(item.get("modifications", 0))
                hotspots.append(
                    {
                        "file": file_path,
                        "modifications": mods,
                    }
                )

            return hotspots
        except Exception:
            return []
    
    def _analyze_git_history(self, repo_path: str, branch: str, since_date: str,
                            file_extensions: List[str]) -> List[Dict]:
        """Analyze git log to find frequently modified files"""
        
        # Get git log with file stats
        cmd = [
            "git", "-C", repo_path,
            "log", branch,
            "--since", since_date,
            "--name-only",
            "--pretty=format:",
            "--"
        ] + [f"*{ext}" for ext in file_extensions]
        
        print(f"   Running git log (may take a moment for large repos)...")
        result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=60)
        
        # Count modifications per file
        modification_counts = {}
        for line in result.stdout.strip().split('\n'):
            if line:
                file_path = line.strip()
                modification_counts[file_path] = modification_counts.get(file_path, 0) + 1
        
        print(f"   Found {len(modification_counts)} files with modifications")
        print(f"   Analyzing file details (this may take a while)...")
        
        # Get last modified date for each file
        hotspots = []
        total_files = len(modification_counts)
        for idx, (file_path, count) in enumerate(modification_counts.items(), 1):
            if idx % 10 == 0 or idx == total_files:
                print(f"   Progress: {idx}/{total_files} files analyzed...", end='\r')
            
            try:
                last_modified = self._get_last_modified_date(repo_path, branch, file_path)
                contributors = self._get_contributors(repo_path, branch, file_path, since_date)
                
                hotspots.append({
                    "file": file_path,
                    "modifications": count,
                    "last_modified": last_modified,
                    "contributors": contributors,
                    "contributor_count": len(contributors)
                })
            except subprocess.TimeoutExpired:
                print(f"\n   ⚠️  Timeout analyzing {file_path}, skipping...")
                continue
            except Exception as e:
                print(f"\n   ⚠️  Error analyzing {file_path}: {e}, skipping...")
                continue
        
        print(f"\n   Analysis complete!")
        return hotspots
        
        return hotspots
    
    def _get_last_modified_date(self, repo_path: str, branch: str, file_path: str) -> str:
        """Get the last modification date for a file"""
        cmd = [
            "git", "-C", repo_path,
            "log", "-1", "--format=%ci", branch, "--", file_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=10)
        return result.stdout.strip()
    
    def _get_contributors(self, repo_path: str, branch: str, file_path: str, since_date: str) -> List[str]:
        """Get unique contributors to a file"""
        cmd = [
            "git", "-C", repo_path,
            "log", branch,
            "--since", since_date,
            "--format=%an",
            "--", file_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=10)
        contributors = list(set(result.stdout.strip().split('\n')))
        return [c for c in contributors if c]  # Remove empty strings
    
    def _count_lines_of_code(self, file_path: Path) -> int:
        """Count lines of code (excluding blanks and comments)"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # Simple LOC counter (excludes blank lines and single-line comments)
            loc = 0
            for line in lines:
                stripped = line.strip()
                if stripped and not self._is_comment_line(stripped, file_path.suffix):
                    loc += 1
            
            return loc
        except Exception:
            return 0
    
    def _is_comment_line(self, line: str, extension: str) -> bool:
        """Check if line is a comment (simple heuristic)"""
        if extension in ['.go', '.java', '.js', '.ts']:
            return line.startswith('//') or line.startswith('/*') or line.startswith('*')
        elif extension == '.py':
            return line.startswith('#')
        return False


if __name__ == "__main__":
    from plugin_system import registry
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python git_hotspot_analyzer.py <repo_path>")
        sys.exit(1)
    
    repo_path = sys.argv[1]
    
    result = registry.run(
        "git-hotspot-analyzer",
        repo_path=repo_path,
        months_back=6,
        min_modifications=3,
        min_loc=300,
        max_loc=5000
    )
    
    if result.success:
        data = result.data
        print(f"\n📊 GIT HOTSPOT ANALYSIS")
        print(f"Repository: {data['repo_path']}")
        print(f"Period: {data['analysis_period']}")
        print(f"Total hotspots: {data['total_hotspots']}")
        
        if data['hotspots']:
            print(f"\n🔥 Top Refactoring Candidates:\n")
            for i, hotspot in enumerate(data['hotspots'][:10], 1):
                print(f"{i}. {hotspot['file']}")
                print(f"   Modifications: {hotspot['modifications']}")
                print(f"   LOC: {hotspot['loc']}")
                print(f"   Contributors: {hotspot['contributor_count']}")
                print(f"   Last Modified: {hotspot['last_modified']}")
                print()
    else:
        print(f"❌ Error: {result.errors}")
