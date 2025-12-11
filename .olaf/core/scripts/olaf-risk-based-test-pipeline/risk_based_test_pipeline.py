#!/usr/bin/env python3
"""
Risk-Based Test Augmentation Pipeline

Workflow:
1. Analyze repository hotspots (cyclomatic complexity + modification frequency)
2. Identify bug-prone files (commit/merge message analysis)
3. Check test coverage (<80% threshold)
4. Create isolated branch for test augmentation
5. Run validation → cleanup → augmentation → revalidation pipeline
6. Optional: Fix bugs found during augmentation (with user authorization)

All operations run in interactive mode (no manual confirmations in agent tools).
"""

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

# Import language adapters
from language_adapters import detect_language, TypeScriptAdapter, JavaScriptAdapter

# Import workflow manager
from workflow_manager import WorkflowManager

# Import existing hotspot analyzer
hotspot_analyzer_path = Path(__file__).parent.parent.parent / 'skills' / 'augment-code-unit-test' / 'tools'
sys.path.insert(0, str(hotspot_analyzer_path))

try:
    from hotspot_analyzer import HotspotAnalyzer, FileHotspot
    HOTSPOT_ANALYZER_AVAILABLE = True
except ImportError:
    HOTSPOT_ANALYZER_AVAILABLE = False
    print("⚠ Warning: hotspot_analyzer.py not found, will use git-only analysis")


class RiskAnalyzer:
    """Analyzes repository to identify high-risk files"""
    
    def __init__(self, repo_path: Path):
        self.repo_path = repo_path
        
    def get_hotspots(self) -> List[Dict]:
        """
        Compute hotspots using cyclomatic complexity + last modification time.
        Returns list of files sorted by risk score (highest first).
        """
        print("\n" + "="*60)
        print("STEP 1: Analyzing Repository Hotspots")
        print("="*60)
        
        # Preferred: use the unified olaf-hotspotizer script first
        try:
            cmd = [
                sys.executable,
                ".olaf/core/scripts/olaf-hotspotizer/olaf-hotspotizer.py",
                "--repo-path",
                str(self.repo_path),
                "--months-back",
                "6",
                "--top",
                "50",
                "--output-json",
                ".olaf/work/analysis/hotspots.json",
            ]
            subprocess.run(
                cmd,
                cwd=self.repo_path,
                check=True,
                capture_output=True,
                text=True,
            )
            hotspots_path = self.repo_path / ".olaf" / "work" / "analysis" / "hotspots.json"
            if hotspots_path.is_file():
                try:
                    data = json.loads(hotspots_path.read_text(encoding="utf-8"))
                except Exception:
                    data = []

                hotspots: List[Dict] = []
                if isinstance(data, list):
                    source_items = data
                elif isinstance(data, dict) and "files" in data:
                    source_items = data["files"]
                else:
                    source_items = []

                for item in source_items:
                    file_path = item.get("file") or item.get("file_path")
                    if not file_path:
                        continue
                    risk = float(item.get("risk_score", 0.0))
                    hotspots.append(
                        {
                            "file": file_path,
                            "modifications": int(item.get("modifications", 0)),
                            "complexity_score": risk,
                            "conditional_density": float(item.get("conditional_density", 0.0)),
                            "risk_score": int(risk),
                        }
                    )

                if hotspots:
                    print(f"✓ Found {len(hotspots)} hotspots using olaf-hotspotizer")
                    return hotspots
        except Exception as e:
            print(f"⚠ olaf-hotspotizer failed: {e}, falling back to legacy analyzers")

        # Legacy: use existing hotspot analyzer if available
        if HOTSPOT_ANALYZER_AVAILABLE:
            try:
                analyzer = HotspotAnalyzer(
                    repo_path=str(self.repo_path),
                    months_to_analyze=6,  # Last 6 months
                )

                hotspot_results = analyzer.analyze_hotspots()

                # Convert to our format
                hotspots = [
                    {
                        "file": hotspot.file_path,
                        "modifications": hotspot.change_frequency,
                        "complexity_score": hotspot.complexity_score,
                        "conditional_density": hotspot.conditional_density,
                        "risk_score": int(hotspot.complexity_score),
                    }
                    for hotspot in hotspot_results
                ]

                print(f"✓ Found {len(hotspots)} hotspots using complexity analysis")
                return hotspots

            except Exception as e:
                print(f"⚠ Hotspot analyzer failed: {e}, falling back to git analysis")

        # Final fallback: Simple git-based analysis
        code_extensions = {'.py', '.java', '.js', '.ts', '.cpp', '.c', '.cs', '.go'}
        
        try:
            # Get files modified in last 6 months with change frequency
            cmd = [
                'git', 'log', '--since="6 months ago"', '--name-only', 
                '--pretty=format:', '--', '*.py', '*.java', '*.js', '*.ts', '*.go', '*.cpp', '*.c', '*.cs'
            ]
            result = subprocess.run(
                cmd, cwd=self.repo_path, capture_output=True, text=True, check=True
            )
            
            # Count modifications per file
            file_changes = {}
            for line in result.stdout.splitlines():
                line = line.strip()
                if line and Path(line).suffix in code_extensions:
                    file_changes[line] = file_changes.get(line, 0) + 1
            
            # Sort by modification frequency
            hotspots = [
                {
                    'file': file,
                    'modifications': count,
                    'risk_score': count  # Simple: just use modification count
                }
                for file, count in sorted(
                    file_changes.items(), key=lambda x: x[1], reverse=True
                )
            ]
            
            print(f"✓ Found {len(hotspots)} modified code files in last 6 months")
            return hotspots
            
        except subprocess.CalledProcessError as e:
            print(f"⚠ Warning: Could not analyze git history: {e}")
            return []
    
    def get_bug_prone_files(self) -> List[Dict]:
        """
        Identify files with most bugs by analyzing commit/merge messages.
        Searches for keywords: 'fix', 'bug', 'issue', 'error', 'crash', etc.
        """
        print("\n" + "="*60)
        print("STEP 2: Identifying Bug-Prone Files")
        print("="*60)
        
        # Define code file extensions to include
        code_extensions = {'.py', '.java', '.js', '.ts', '.tsx', '.jsx', '.cpp', '.c', '.cs', '.go', '.rb', '.php', '.rs', '.kt', '.swift'}
        bug_keywords = ['fix', 'bug', 'issue', 'error', 'crash', 'defect', 'fault']
        
        try:
            # Get commit messages with file changes
            cmd = [
                'git', 'log', '--since="6 months ago"', '--name-only',
                '--pretty=format:%s||COMMIT||', '--'
            ]
            result = subprocess.run(
                cmd, cwd=self.repo_path, capture_output=True, text=True, check=True
            )
            
            # Parse commits and identify bug fixes
            file_bug_count = {}
            current_message = ""
            
            for line in result.stdout.splitlines():
                if '||COMMIT||' in line:
                    current_message = line.replace('||COMMIT||', '').lower()
                elif line.strip() and any(kw in current_message for kw in bug_keywords):
                    # This file was changed in a bug fix commit
                    # Only count if it's a code file
                    file_path = line.strip()
                    if Path(file_path).suffix.lower() in code_extensions:
                        file_bug_count[file_path] = file_bug_count.get(file_path, 0) + 1
            
            # Sort by bug count
            bug_prone = [
                {
                    'file': file,
                    'bug_fixes': count,
                    'risk_score': count * 10  # Weight bugs higher than modifications
                }
                for file, count in sorted(
                    file_bug_count.items(), key=lambda x: x[1], reverse=True
                )
            ]
            
            print(f"✓ Found {len(bug_prone)} code files with bug fix history")
            if bug_prone:
                print(f"\nTop 5 bug-prone files:")
                for item in bug_prone[:5]:
                    print(f"  - {item['file']}: {item['bug_fixes']} bug fixes")
            
            return bug_prone
            
        except subprocess.CalledProcessError as e:
            print(f"⚠ Warning: Could not analyze commit messages: {e}")
            return []
    
    def combine_risk_scores(
        self, hotspots: List[Dict], bug_prone: List[Dict]
    ) -> List[Dict]:
        """Combine hotspot and bug-prone analysis into unified risk ranking"""
        print("\n" + "="*60)
        print("STEP 3: Computing Combined Risk Scores")
        print("="*60)
        
        # Define code file extensions to include
        code_extensions = {'.py', '.java', '.js', '.ts', '.tsx', '.jsx', '.cpp', '.c', '.cs', '.go', '.rb', '.php', '.rs', '.kt', '.swift'}
        
        # Merge scores
        all_files = {}
        
        for item in hotspots:
            file = item['file']
            all_files[file] = {
                'file': file,
                'modifications': item.get('modifications', 0),
                'bug_fixes': 0,
                'risk_score': item.get('risk_score', 0)
            }
        
        for item in bug_prone:
            file = item['file']
            if file in all_files:
                all_files[file]['bug_fixes'] = item['bug_fixes']
                all_files[file]['risk_score'] += item['risk_score']
            else:
                all_files[file] = {
                    'file': file,
                    'modifications': 0,
                    'bug_fixes': item['bug_fixes'],
                    'risk_score': item['risk_score']
                }
        
        # Sort by risk score
        ranked = sorted(
            all_files.values(), key=lambda x: x['risk_score'], reverse=True
        )
        
        # Filter to only include code files (exclude .md, .json, .yml, etc.)
        code_files = [
            item for item in ranked 
            if Path(item['file']).suffix.lower() in code_extensions
        ]
        
        excluded_count = len(ranked) - len(code_files)
        if excluded_count > 0:
            print(f"✓ Filtered out {excluded_count} non-code files (docs, configs, etc.)")
        
        print(f"✓ Ranked {len(code_files)} code files by risk score")
        print(f"\nTop 10 highest-risk files:")
        for i, item in enumerate(code_files[:10], 1):
            print(
                f"  {i}. {item['file']}: "
                f"score={item['risk_score']}, "
                f"mods={item['modifications']}, "
                f"bugs={item['bug_fixes']}"
            )
        
        return code_files


class CoverageAnalyzer:
    """Analyzes test coverage for files"""
    
    def __init__(self, repo_path: Path):
        self.repo_path = repo_path
        self._coverage_data = None
        self._load_coverage_data()
    
    def _load_coverage_data(self):
        """Try to load existing coverage data from common coverage tools"""
        # Try pytest-cov / coverage.py (.coverage file)
        coverage_file = self.repo_path / '.coverage'
        if coverage_file.exists():
            try:
                import coverage
                cov = coverage.Coverage(data_file=str(coverage_file))
                cov.load()
                self._coverage_data = {}
                
                # Get coverage for each file
                for file_path in cov.get_data().measured_files():
                    analysis = cov.analysis(file_path)
                    if analysis:
                        executed = len(analysis[1])  # Executed lines
                        missing = len(analysis[2])   # Missing lines
                        total = executed + missing
                        if total > 0:
                            pct = (executed / total) * 100
                            # Convert to relative path
                            rel_path = str(Path(file_path).relative_to(self.repo_path))
                            self._coverage_data[rel_path] = pct
                
                print(f"✓ Loaded coverage data for {len(self._coverage_data)} files")
            except (ImportError, Exception) as e:
                print(f"⚠ Could not load .coverage file: {e}")
        
        # Try Go coverage (coverage.out)
        go_coverage = self.repo_path / 'coverage.out'
        if go_coverage.exists() and not self._coverage_data:
            print("ℹ Found Go coverage.out but parsing not yet implemented")
        
        # Try Jest/Istanbul coverage (coverage/coverage-final.json)
        jest_coverage = self.repo_path / 'coverage' / 'coverage-final.json'
        if jest_coverage.exists() and not self._coverage_data:
            try:
                import json
                with open(jest_coverage) as f:
                    data = json.load(f)
                self._coverage_data = {}
                for file_path, metrics in data.items():
                    rel_path = str(Path(file_path).relative_to(self.repo_path))
                    if 'statements' in metrics:
                        stmt = metrics['statements']
                        if stmt.get('total', 0) > 0:
                            pct = (stmt.get('covered', 0) / stmt['total']) * 100
                            self._coverage_data[rel_path] = pct
                print(f"✓ Loaded Jest coverage for {len(self._coverage_data)} files")
            except Exception as e:
                print(f"⚠ Could not load Jest coverage: {e}")
    
    def get_coverage(self, file_path: str) -> Optional[float]:
        """Get test coverage percentage for a specific file"""
        if self._coverage_data:
            # Try exact match
            if file_path in self._coverage_data:
                return self._coverage_data[file_path]
            
            # Try normalized path (forward slashes)
            normalized = file_path.replace('\\', '/')
            if normalized in self._coverage_data:
                return self._coverage_data[normalized]
        
        return None
    
    def filter_by_coverage(
        self, ranked_files: List[Dict], threshold: float = 80.0
    ) -> List[Dict]:
        """Filter files with coverage < threshold% by RUNNING their tests NOW"""
        print("\n" + "="*60)
        print(f"STEP 4: Measuring Current Coverage (Running Tests)")
        print("="*60)
        
        needs_augmentation = []
        
        for item in ranked_files:
            file_path = item['file']
            
            # Detect language from extension
            file_ext = Path(file_path).suffix
            language = None
            effective_threshold = threshold
            
            if file_ext == '.py':
                language = 'python'
            elif file_ext in ['.ts', '.tsx', '.js', '.jsx']:
                language = 'typescript'
            elif file_ext == '.go':
                language = 'go'
                # For Go CLI tools, we'll measure function-level coverage instead
                # Keep 80% threshold but apply it to testable functions only
            
            if not language:
                print(f"  {file_path}: Unknown language (will augment)")
                needs_augmentation.append(item)
                continue
            
            # Find and run existing test file
            test_file = self._find_test_file(file_path, language)
            
            if not test_file:
                print(f"  {file_path}: No test file found (will augment)")
                needs_augmentation.append(item)
                continue
            
            print(f"  {file_path}: Found test {test_file}, running...")
            result = self._run_tests_with_coverage(file_path, language)
            
            coverage = result.get('coverage', 0.0)
            item['baseline_coverage'] = coverage
            
            # For CLI files, also compute function-level coverage
            func_analysis = None
            if file_ext == '.go' and self._is_cli_file(file_path):
                func_analysis = self._analyze_function_coverage(file_path, language)
                if 'error' not in func_analysis:
                    func_cov = func_analysis['function_coverage']
                    print(f"    → Function coverage: {func_analysis['total_tested']}/{func_analysis['total_testable']} testable functions ({func_cov:.1f}%)")
                    print(f"    → Skipped {len(func_analysis['cli_functions'])} CLI handlers (main, handle*)")
                    
                    # Use function coverage as the metric for CLI files
                    coverage = func_cov
                    item['baseline_coverage'] = coverage  # Update baseline to use function coverage
                    item['function_coverage'] = func_analysis
            
            if coverage < effective_threshold:
                print(f"    ✓ Current coverage: {coverage:.1f}% (below {effective_threshold}% threshold)")
                needs_augmentation.append(item)
            else:
                print(f"    ✓ Current coverage: {coverage:.1f}% (sufficient for this file type)")
        
        print(f"\n✓ {len(needs_augmentation)} files need test augmentation")
        return needs_augmentation
    
    def _is_cli_file(self, file_path: str) -> bool:
        """Check if a Go file contains main function (CLI entry point)"""
        try:
            with open(self.repo_path / file_path, 'r') as f:
                content = f.read()
                return 'func main()' in content
        except:
            return False
    
    def _analyze_function_coverage(self, file_path: str, language: str) -> Dict:
        """
        Analyze coverage at function level - returns testable vs tested functions.
        More meaningful than line coverage for CLI tools.
        """
        import re
        
        try:
            full_path = self.repo_path / file_path
            with open(full_path, 'r') as f:
                content = f.read()
            
            testable_funcs = []
            cli_funcs = []  # Functions we don't expect to unit test
            
            if language == 'go':
                # Find all functions: func name(...) or func (r *Type) name(...)
                # Match both exported (uppercase) and unexported (lowercase)
                func_pattern = r'func\s+(?:\([^)]+\)\s+)?([a-zA-Z][a-zA-Z0-9]*)\s*\('
                matches = re.finditer(func_pattern, content)
                
                for match in matches:
                    func_name = match.group(1)
                    # Skip main and CLI handlers (handle*, print*, api*)
                    if (func_name == 'main' or 
                        func_name.startswith('handle') or 
                        func_name.startswith('print') or
                        func_name.startswith('api')):
                        cli_funcs.append(func_name)
                    else:
                        # Testable utility functions (exported or unexported)
                        testable_funcs.append(func_name)
            
            elif language == 'python':
                # Find public functions and methods (not starting with _)
                # Match both standalone functions and class methods
                func_pattern = r'^\s*def\s+([a-zA-Z][a-zA-Z0-9_]*)\s*\('
                matches = re.finditer(func_pattern, content, re.MULTILINE)
                
                for match in matches:
                    func_name = match.group(1)
                    # Skip private methods and common CLI patterns
                    if (not func_name.startswith('_') and 
                        func_name not in ['main', 'parse_args', 'run']):
                        testable_funcs.append(func_name)
            
            elif language in ['typescript', 'javascript']:
                # Find exported functions
                func_pattern = r'export\s+(?:async\s+)?function\s+([a-zA-Z][a-zA-Z0-9_]*)\s*\('
                matches = re.finditer(func_pattern, content)
                
                for match in matches:
                    testable_funcs.append(match.group(1))
            
            # Now check which testable functions have tests
            test_file = self._find_test_file(file_path, language)
            tested_funcs = []
            
            if test_file:
                test_path = self.repo_path / test_file
                if test_path.exists():
                    with open(test_path, 'r') as f:
                        test_content = f.read()
                    
                    # Check which functions are referenced in tests
                    for func in testable_funcs:
                        # Look for function name in test
                        if func.lower() in test_content.lower():
                            tested_funcs.append(func)
            
            total_testable = len(testable_funcs)
            total_tested = len(tested_funcs)
            coverage_pct = (total_tested / total_testable * 100) if total_testable > 0 else 0
            
            return {
                'testable_functions': testable_funcs,
                'tested_functions': tested_funcs,
                'cli_functions': cli_funcs,
                'function_coverage': coverage_pct,
                'total_testable': total_testable,
                'total_tested': total_tested
            }
        
        except Exception as e:
            return {
                'error': str(e),
                'function_coverage': 0,
                'total_testable': 0,
                'total_tested': 0
            }
    
    def _find_test_file(self, source_file: str, language: str) -> Optional[str]:
        """Find the test file for a given source file"""
        source_path = Path(source_file)
        source_dir = source_path.parent
        source_name = source_path.stem
        
        if language == 'python':
            # Extract relative path from src/ if it exists
            parts = source_path.parts
            if 'src' in parts:
                src_index = parts.index('src')
                relative_path = Path(*parts[src_index + 1:])
                rel_dir = relative_path.parent
                rel_name = relative_path.stem
            else:
                rel_dir = source_dir
                rel_name = source_name
            
            patterns = [
                # Co-located tests
                source_dir / f'test_{source_name}.py',
                source_dir / f'{source_name}_test.py',
                # Separate test directories
                Path('test') / rel_dir / f'test_{rel_name}.py',
                Path('tests') / rel_dir / f'test_{rel_name}.py',
                Path('test') / 'unit' / rel_dir / f'test_{rel_name}.py',
                Path('tests') / 'unit' / rel_dir / f'test_{rel_name}.py',
            ]
        elif language == 'typescript':
            ext = source_path.suffix
            # Extract relative path from src/ if it exists
            parts = source_path.parts
            if 'src' in parts:
                src_index = parts.index('src')
                relative_path = Path(*parts[src_index + 1:])
                rel_dir = relative_path.parent
                rel_name = relative_path.stem
            else:
                rel_dir = source_dir
                rel_name = source_name
            
            patterns = [
                # Co-located tests
                source_dir / f'{source_name}.test{ext}',
                source_dir / f'{source_name}.spec{ext}',
                source_dir / '__tests__' / f'{source_name}.test{ext}',
                # Separate test directories (common in TS/JS projects)
                Path('test') / rel_dir / f'{rel_name}.test{ext}',
                Path('test') / 'unit' / rel_dir / f'{rel_name}.test{ext}',
                Path('tests') / rel_dir / f'{rel_name}.test{ext}',
                Path('__tests__') / rel_dir / f'{rel_name}.test{ext}',
            ]
        elif language == 'go':
            patterns = [
                source_dir / f'{source_name}_test.go',
            ]
        else:
            return None
        
        for pattern in patterns:
            test_path = self.repo_path / pattern
            if test_path.exists():
                return str(pattern)
        
        return None
    
    def _run_tests_with_coverage(self, source_file: str, language: str) -> Dict:
        """Run tests for a file and return coverage results"""
        import subprocess
        import re
        
        try:
            source_path = Path(source_file)
            file_ext = source_path.suffix
            
            # Build test command based on language
            if language == 'python':
                cmd = ['pytest', '--cov=' + str(source_path.parent), '--cov-report=term']
                test_cwd = self.repo_path
            elif language == 'typescript':
                cmd = ['npm', 'test', '--', '--coverage']
                test_cwd = self.repo_path
            elif language == 'go':
                # For Go, run tests in the package directory
                cmd = ['go', 'test', '-cover', '-coverprofile=coverage.out']
                test_cwd = self.repo_path / source_path.parent
            else:
                return {'success': False, 'coverage': 0.0, 'error': 'Unknown language'}
            
            result = subprocess.run(
                cmd, cwd=test_cwd, capture_output=True, text=True, timeout=60
            )
            
            # Parse coverage from output
            coverage_pct = self._parse_coverage(result.stdout + result.stderr, file_ext)
            
            return {
                'success': result.returncode == 0,
                'coverage': coverage_pct,
                'tests_passed': result.returncode == 0,
                'output': result.stdout + result.stderr
            }
            
        except subprocess.TimeoutExpired:
            return {'success': False, 'coverage': 0.0, 'error': 'Test execution timeout'}
        except Exception as e:
            return {'success': False, 'coverage': 0.0, 'error': str(e)}
    
    def _parse_coverage(self, output: str, file_ext: str) -> float:
        """Parse coverage percentage from test output"""
        import re
        
        if file_ext == '.py':
            match = re.search(r'TOTAL\s+\d+\s+\d+\s+(\d+)%', output)
            if match:
                return float(match.group(1))
        
        elif file_ext in ['.ts', '.tsx', '.js', '.jsx']:
            match = re.search(r'Statements\s+:\s+(\d+\.?\d*)%', output)
            if match:
                return float(match.group(1))
        
        elif file_ext == '.go':
            match = re.search(r'coverage:\s+(\d+\.?\d*)%', output)
            if match:
                return float(match.group(1))
        
        return 0.0


class BranchManager:
    """Manages git branch creation for isolated test work"""
    
    def __init__(self, repo_path: Path):
        self.repo_path = repo_path
    
    def create_augmentation_branch(self) -> str:
        """Create timestamped branch for test augmentation work"""
        print("\n" + "="*60)
        print("STEP 5: Creating Isolated Branch")
        print("="*60)
        
        timestamp = datetime.now().strftime("%Y%m%d-%H%M")
        branch_name = f"olaf-straf-unit-test-augmentation-{timestamp}"
        
        try:
            # Create and checkout new branch
            subprocess.run(
                ['git', 'checkout', '-b', branch_name],
                cwd=self.repo_path,
                check=True,
                capture_output=True
            )
            
            print(f"✓ Created and switched to branch: {branch_name}")
            return branch_name
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to create branch: {e}")
            raise


class TestPipeline:
    """Runs validation → cleanup → augmentation → revalidation pipeline"""
    
    def __init__(self, repo_path: Path, interactive: bool = True, 
                 language_adapter=None, workflow_manager=None):
        self.repo_path = repo_path
        self.interactive = interactive
        self.workflow = workflow_manager
        
        # Auto-detect language adapter if not provided
        if language_adapter is None:
            self.adapter = detect_language(repo_path)
            if self.adapter:
                lang_name = self.adapter.__class__.__name__.replace('Adapter', '')
                print(f"✓ Detected primary language: {lang_name}")
            else:
                # Multi-language repo - that's fine, we'll detect per-file
                self.adapter = None
        else:
            self.adapter = language_adapter
    
    def _analyze_refactoring_domains(self, source_file: str, language: str) -> Optional[Dict]:
        """
        Analyze large file to identify SRP violations and refactoring domains.
        Returns refactoring plan or None if analysis fails.
        """
        import subprocess
        import time
        
        source_path = Path(source_file)
        refactoring_plan_path = source_path.parent / f"{source_path.stem}.refactoring-plan.json"
        prompt_path = Path(__file__).parent / 'prompts' / 'analyze-refactoring-domains.md'
        
        if not prompt_path.exists():
            print(f"  ✗ Prompt not found: {prompt_path}")
            return None
        
        # Pre-read the source file to avoid LLM tool timeout
        try:
            with open(source_path, 'r', encoding='utf-8') as f:
                source_content = f.read()
            line_count = source_content.count('\n') + 1
        except Exception as e:
            print(f"  ✗ Failed to read source file: {e}")
            return None
        
        # Prepare context for LLM with embedded source code
        context = f"""Analyze refactoring domains for {source_file} ({language} file, {line_count} lines).
Save the analysis to: {refactoring_plan_path}

SOURCE CODE:
```{language}
{source_content}
```

Analyze this code and create a refactoring plan JSON file."""
        
        # Build command to invoke olaf_strands_agent
        # Embed source code in context to avoid slow read_code_lines tool
        # But keep file_write tool enabled to save the JSON result
        cmd = [
            sys.executable,
            str(Path(__file__).parent / 'olaf_strands_agent.py'),
            '--prompt', str(prompt_path),
            '--context', context,
            '--aws-profile', 'bedrock',
            '--tool-mode', 'auto',  # Keep tools for file_write
            '--project-root', str(self.repo_path),
        ]
        
        # Retry logic for network errors
        max_retries = 3
        retry_delay = 30  # seconds
        timeout = 300  # 5 minutes
        
        for attempt in range(1, max_retries + 1):
            try:
                if attempt > 1:
                    print(f"  → Retry {attempt}/{max_retries} after {retry_delay}s delay...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                
                print(f"  → Invoking LLM for domain analysis...")
                print(f"  → This may take 2-5 minutes for large files...")
                
                result = subprocess.run(
                    cmd,
                    cwd=str(self.repo_path),
                    timeout=timeout,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True
                )
                
                # Print last few lines of output for debugging
                if result.stdout:
                    lines = result.stdout.strip().split('\n')
                    if len(lines) > 5:
                        print(f"  → Last output lines:")
                        for line in lines[-5:]:
                            print(f"    {line[:100]}")
                
                
                if result.returncode != 0:
                    # Check if it's a network error (retry) or other error (fail)
                    stderr_lower = result.stdout.lower() if result.stdout else ""
                    if any(keyword in stderr_lower for keyword in ['connectionerror', 'timeout', 'chunked', 'socket']):
                        if attempt < max_retries:
                            print(f"  ⚠ Network error detected, will retry...")
                            continue
                        else:
                            print(f"  ✗ Network errors persist after {max_retries} attempts")
                            return None
                    else:
                        print(f"  ✗ Domain analysis failed: {result.stdout[:200] if result.stdout else 'No output'}")
                        return None
                
                # Check if the LLM created the JSON file using file_write tool
                if refactoring_plan_path.exists():
                    with open(refactoring_plan_path) as f:
                        plan = json.load(f)
                    print(f"  ✓ Identified {len(plan.get('domains', []))} refactoring domains")
                    return plan
                else:
                    print(f"  ✗ LLM did not create the refactoring plan file")
                    print(f"  Expected: {refactoring_plan_path}")
                    return None
                    
            except subprocess.TimeoutExpired:
                if attempt < max_retries:
                    print(f"  ⚠ Timed out after {timeout}s, will retry...")
                    continue
                else:
                    print(f"  ✗ Domain analysis timed out after {max_retries} attempts")
                    print(f"  → File may be too complex for automated analysis")
                    print(f"  → Consider manually creating: {refactoring_plan_path.name}")
                    return None
            except Exception as e:
                if attempt < max_retries:
                    print(f"  ⚠ Error: {e}, will retry...")
                    continue
                else:
                    print(f"  ✗ Domain analysis error after {max_retries} attempts: {e}")
                    return None
        
        return None  # All retries exhausted
    
    def _split_test_file_by_domains(self, test_file_path: str, refactoring_plan_path: Path) -> Dict:
        """
        Split existing monolithic test file into domain-specific test files.
        Uses LLM to analyze test functions and map them to refactoring domains.
        
        Args:
            test_file_path: Path to existing test file
            refactoring_plan_path: Path to refactoring plan JSON
        
        Returns:
            Dict with success status and list of created test files
        """
        import subprocess
        import time
        
        test_path = Path(test_file_path)
        prompt_path = Path(__file__).parent / 'prompts' / 'split-test-by-domains.md'
        
        # Load refactoring plan
        with open(refactoring_plan_path) as f:
            plan = json.load(f)
        
        # Pre-read the test file
        try:
            with open(test_path, 'r', encoding='utf-8') as f:
                test_content = f.read()
        except Exception as e:
            return {'success': False, 'error': f'Failed to read test file: {e}'}
        
        # Prepare context with embedded test content and plan
        context = f"""Split existing test file by refactoring domains.

TEST FILE: {test_file_path}
REFACTORING PLAN: {refactoring_plan_path}

DOMAINS (from plan):
{json.dumps(plan.get('domains', []), indent=2)}

EXISTING TEST CODE:
```
{test_content}
```

Analyze each test function and assign it to the appropriate domain.
Create separate test files for each domain using the file_write tool:
- git_operations_test.go (for parseGitRemote tests, etc.)
- file_operations_test.go (for copyDir tests, calculateSHA256 tests, etc.)
- archive_operations_test.go (for createZip tests, extractZip tests, etc.)
etc.

Each domain test file should include:
- Package declaration
- Necessary imports
- Only the test functions for that domain's functions
- Helper functions used by those tests
"""
        
        # Build command
        cmd = [
            sys.executable,
            str(Path(__file__).parent / 'olaf_strands_agent.py'),
            '--prompt', str(prompt_path),
            '--context', context,
            '--aws-profile', 'bedrock',
            '--tool-mode', 'auto',
            '--project-root', str(self.repo_path),
        ]
        
        # Execute with retry logic
        max_retries = 2
        retry_delay = 30
        timeout = 300
        
        for attempt in range(1, max_retries + 1):
            try:
                if attempt > 1:
                    print(f"  → Retry {attempt}/{max_retries} after {retry_delay}s...")
                    time.sleep(retry_delay)
                
                print(f"  → Invoking LLM to split test file...")
                
                result = subprocess.run(
                    cmd,
                    cwd=str(self.repo_path),
                    timeout=timeout,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True
                )
                
                if result.returncode != 0:
                    stderr_lower = result.stdout.lower() if result.stdout else ""
                    if any(keyword in stderr_lower for keyword in ['connectionerror', 'timeout', 'chunked', 'socket']):
                        if attempt < max_retries:
                            print(f"  ⚠ Network error, retrying...")
                            continue
                    return {'success': False, 'error': f'LLM invocation failed: {result.stdout[:200]}'}
                
                # Check which domain test files were created
                test_dir = test_path.parent
                created_files = []
                
                for domain in plan.get('domains', []):
                    domain_name = domain['name']
                    # Check for Go test file naming convention
                    domain_test_file = test_dir / f"{domain_name}_test.go"
                    if domain_test_file.exists():
                        created_files.append(str(domain_test_file))
                
                if created_files:
                    return {'success': True, 'created_files': created_files}
                else:
                    return {'success': False, 'error': 'No domain test files were created'}
                    
            except subprocess.TimeoutExpired:
                if attempt < max_retries:
                    print(f"  ⚠ Timed out, retrying...")
                    continue
                return {'success': False, 'error': f'Timeout after {max_retries} attempts'}
            except Exception as e:
                if attempt < max_retries:
                    print(f"  ⚠ Error: {e}, retrying...")
                    continue
                return {'success': False, 'error': str(e)}
        
        return {'success': False, 'error': 'All retries exhausted'}
    
    def run_pipeline(self, target_file: str, file_info: Dict = None) -> Dict:
        """
        Run complete test pipeline for a single file.
        
        Steps:
        0. Use baseline coverage (already measured in filter step)
        1. Validate existing tests (detect conflicts)
        2. Cleanup conflicting tests
        3. Augment test coverage
        4. Run tests and check if they pass
        5. Revalidate (ensure no new conflicts)
        6. Optional: Fix bugs if found
        
        Args:
            target_file: Path to the source file to augment tests for
            file_info: Dict with file metadata including 'baseline_coverage'
        
        Returns:
            Dict with pipeline results and status
        """
        print("\n" + "="*60)
        print(f"RUNNING TEST PIPELINE: {target_file}")
        print("="*60)
        
        file_info = file_info or {}
        
        results = {
            'file': target_file,
            'validation_passed': False,
            'cleanup_performed': False,
            'augmentation_completed': False,
            'bugs_found': [],
            'bugs_fixed': [],
            'baseline_coverage': 0.0,
            'final_coverage': 0.0,
            'coverage_improvement': 0.0
        }
        
        # Step 0a: Check if large file needs refactoring domain analysis
        source_path = self.repo_path / target_file
        refactoring_plan_path = source_path.parent / f"{source_path.stem}.refactoring-plan.json"
        
        # Detect language for this file (needed throughout the pipeline)
        file_ext = source_path.suffix
        
        # Initialize plan variable
        plan = None
        
        # Step 0a: Check if large file WITHOUT existing tests needs domain analysis
        # ONLY create refactoring plan if: file >1000 lines AND no test file exists yet
        # If tests already exist, keep using the existing test file structure
        if source_path.exists():
            line_count = len(source_path.read_text(errors='ignore').splitlines())
            
            # Check if test file exists
            test_file_path = self._find_test_file(target_file, file_ext)
            test_exists = test_file_path and Path(test_file_path).exists()
            
            print(f"\n[DEBUG] Large file analysis:")
            print(f"  Source: {source_path.name} ({line_count} lines)")
            print(f"  Test exists: {test_exists}")
            print(f"  Refactoring plan exists: {refactoring_plan_path.exists()}")
            
            # Only analyze domains for large files WITHOUT existing tests
            if line_count > 1000 and not test_exists and not refactoring_plan_path.exists():
                print(f"\n[0a/6] Large file with no tests - analyzing refactoring domains...")
                print("  → This will create domain-specific test file structure")
                
                # Detect language
                if file_ext == '.go':
                    language = 'go'
                elif file_ext == '.py':
                    language = 'python'
                elif file_ext in ['.ts', '.tsx']:
                    language = 'typescript'
                elif file_ext in ['.js', '.jsx']:
                    language = 'javascript'
                else:
                    language = 'unknown'
                
                if language != 'unknown':
                    plan = self._analyze_refactoring_domains(str(source_path), language)
                    if plan:
                        # Save refactoring plan
                        with open(refactoring_plan_path, 'w') as f:
                            json.dump(plan, f, indent=2)
                        print(f"  ✓ Saved refactoring plan: {refactoring_plan_path.name}")
                        print(f"  ✓ Will create {len(plan.get('domains', []))} domain-specific test files")
                    else:
                        print("  → Domain analysis failed, will use single test file")
                else:
                    print(f"  → Unsupported language: {file_ext}")
            elif line_count > 1000 and test_exists:
                print(f"\n[0a/6] Large file with existing tests - keeping current test structure")
                print("  → Test file already exists, no refactoring needed")
            elif refactoring_plan_path.exists():
                # Plan exists from previous run - load it
                print(f"\n[0a/6] Found existing refactoring plan: {refactoring_plan_path.name}")
                try:
                    with open(refactoring_plan_path, encoding='utf-8-sig') as f:
                        plan = json.load(f)
                        print(f"  → {len(plan.get('domains', []))} domains identified")
                except (json.JSONDecodeError, Exception) as e:
                    print(f"  ⚠ Warning: Could not parse refactoring plan: {e}")
                    plan = None
        
        # Step 0c: Use pre-measured baseline from filtering step
        # (Already measured in filter_by_coverage when we ran existing tests)
        print("\n[0/6] Using pre-measured baseline coverage...")
        baseline_coverage = file_info.get('baseline_coverage', 0.0)
        results['baseline_coverage'] = baseline_coverage
        print(f"  Baseline coverage: {baseline_coverage:.1f}%")
        
        # Step 1: Validate existing tests
        print("\n[1/6] Validating existing tests...")
        validation_result = self._validate_tests(target_file)
        results['validation_passed'] = validation_result['conflicts'] == 0
        
        # Step 2: Cleanup if needed
        if not results['validation_passed']:
            print("\n[2/6] Cleaning up conflicting tests...")
            cleanup_result = self._cleanup_tests(validation_result['action_file'])
            results['cleanup_performed'] = cleanup_result['success']
            
            # Revalidate after cleanup
            print("\n[2.5/6] Revalidating after cleanup...")
            validation_result = self._validate_tests(target_file)
            results['validation_passed'] = validation_result['conflicts'] == 0
        else:
            print("\n[2/6] No conflicts found, skipping cleanup")
        
        # Step 3: Augment tests
        print("\n[3/6] Augmenting test coverage...")
        augmentation_result = self._augment_tests(target_file)
        results['augmentation_completed'] = augmentation_result['success']
        results['bugs_found'] = augmentation_result.get('test_failures', [])
        
        # Step 4: Run tests after augmentation (check if they pass)
        print("\n[4/7] Running augmented tests...")
        test_run = self._run_tests_with_coverage(target_file)
        results['final_coverage'] = test_run.get('coverage', 0.0)
        results['tests_passed'] = test_run.get('success', False)
        
        if not results['tests_passed']:
            print(f"  ✗ Tests FAILED - need to investigate")
            results['bugs_found'] = ['Test failures detected']
        else:
            print(f"  ✓ All tests PASSED")
        
        print(f"  Coverage: {results['final_coverage']:.1f}%")
        
        # Step 5: If tests failed, distinguish test bugs from real bugs
        if not results['tests_passed']:
            print("\n[5/7] Analyzing test failures...")
            print("  Checking for test conflicts/bugs...")
            
            # Re-validate to see if new tests have conflicts
            conflict_check = self._validate_tests(target_file)
            if conflict_check['conflicts'] > 0:
                print(f"  ⚠ Found {conflict_check['conflicts']} test conflicts - these are TEST BUGS")
                print("  Cleaning up test bugs...")
                cleanup_result = self._cleanup_tests(conflict_check['action_file'])
                
                if cleanup_result['success']:
                    # Re-run tests after cleaning up test bugs
                    print("\n[5.5/7] Re-running tests after cleanup...")
                    test_run = self._run_tests_with_coverage(target_file)
                    results['final_coverage'] = test_run.get('coverage', 0.0)
                    results['tests_passed'] = test_run.get('success', False)
                    
                    if results['tests_passed']:
                        print(f"  ✓ Tests now PASS after fixing test bugs")
                        results['bugs_found'] = []
                    else:
                        print(f"  ⚠ Tests still fail - likely REAL BUGS in source code")
            else:
                print(f"  ℹ No test conflicts - failures indicate REAL BUGS in source code")
        
        # Step 6: Calculate and report coverage improvement
        print("\n[6/7] Coverage Analysis...")
        results['coverage_improvement'] = results['final_coverage'] - results['baseline_coverage']
        print(f"  Baseline:    {results['baseline_coverage']:.1f}%")
        print(f"  Final:       {results['final_coverage']:.1f}%")
        
        # Emphasize the per-file improvement
        if results['coverage_improvement'] > 10:
            print(f"  🚀 MAJOR IMPROVEMENT: +{results['coverage_improvement']:.1f}%")
        elif results['coverage_improvement'] > 5:
            print(f"  ✓ Good improvement: +{results['coverage_improvement']:.1f}%")
        elif results['coverage_improvement'] > 0:
            print(f"  ~ Minor improvement: +{results['coverage_improvement']:.1f}%")
        elif results['coverage_improvement'] < 0:
            print(f"  ✗ Coverage decreased: {results['coverage_improvement']:.1f}%")
        else:
            print(f"  ~ No change in coverage")
        
        # Step 7: Optional bug fixing for REAL bugs
        if not results['tests_passed'] and self.interactive:
            print(f"\n[7/7] Tests reveal potential bugs in source code")
            user_input = input("Do you want to attempt automatic bug fixing? [y/N]: ")
            
            if user_input.lower() == 'y':
                print("Running bug fixing pipeline...")
                fix_result = self._fix_bugs(target_file)
                results['bugs_fixed'] = fix_result.get('fixed', [])
                
                # Re-measure coverage after fixes
                print("\n[7.5/7] Re-running tests after bug fixes...")
                final_after_fix = self._run_tests_with_coverage(target_file)
                results['final_coverage'] = final_after_fix.get('coverage', 0.0)
                results['tests_passed'] = final_after_fix.get('success', False)
                results['coverage_improvement'] = results['final_coverage'] - results['baseline_coverage']
                
                if results['tests_passed']:
                    print(f"  ✓ All tests now PASS after fixes")
                else:
                    print(f"  ⚠ Some tests still fail")
                    
                print(f"  Final coverage: {results['final_coverage']:.1f}%")
                print(f"  Total improvement: +{results['coverage_improvement']:.1f}%")
        elif not results['tests_passed']:
            print(f"\n[7/7] Tests failed but not in interactive mode - skipping auto-fix")
        else:
            print("\n[7/7] All tests passing - no bug fixing needed")
        
        return results
    
    def _run_tests_with_coverage(self, target_file: str) -> Dict:
        """Run tests and measure coverage for the target file"""
        try:
            file_ext = Path(target_file).suffix.lower()
            
            # Determine test command based on language
            if file_ext == '.py':
                # Python: pytest with coverage
                test_file = self._find_test_file(target_file, 'python')
                if not test_file:
                    return {'success': False, 'coverage': 0.0, 'error': 'No test file found'}
                
                cmd = [
                    sys.executable, '-m', 'pytest',
                    test_file,
                    f'--cov={target_file}',
                    '--cov-report=term-missing',
                    '--cov-report=json',
                    '-v'
                ]
                
            elif file_ext in ['.ts', '.tsx', '.js', '.jsx']:
                # TypeScript/JavaScript: Jest or Vitest
                test_file = self._find_test_file(target_file, 'typescript')
                if not test_file:
                    return {'success': False, 'coverage': 0.0, 'error': 'No test file found'}
                
                # Try Jest first
                cmd = ['npx', 'jest', test_file, '--coverage', '--collectCoverageFrom', target_file]
                
            elif file_ext == '.go':
                # Go: go test with coverage
                test_file = self._find_test_file(target_file, 'go')
                if not test_file:
                    return {'success': False, 'coverage': 0.0, 'error': 'No test file found'}
                
                # Go tests run in the package directory
                pkg_dir = Path(target_file).parent
                cmd = ['go', 'test', '-v', '-cover', '-coverprofile=coverage.out']
                
            else:
                return {'success': False, 'coverage': 0.0, 'error': f'Unsupported file type: {file_ext}'}
            
            print(f"  Running tests: {' '.join(cmd)}")
            
            # Set correct working directory for Go tests
            if file_ext == '.go':
                test_cwd = self.repo_path / pkg_dir
            else:
                test_cwd = self.repo_path
                
            result = subprocess.run(
                cmd, cwd=test_cwd, capture_output=True, text=True
            )
            
            # Parse coverage from output
            coverage_pct = self._parse_coverage(result.stdout + result.stderr, file_ext)
            
            return {
                'success': result.returncode == 0,
                'coverage': coverage_pct,
                'tests_passed': result.returncode == 0,
                'output': result.stdout + result.stderr
            }
            
        except Exception as e:
            print(f"  ⚠ Could not run tests: {e}")
            return {'success': False, 'coverage': 0.0, 'error': str(e)}
    
    def _find_test_file(self, source_file: str, language: str) -> Optional[str]:
        """Find the test file for a given source file"""
        source_path = Path(source_file)
        source_dir = source_path.parent
        source_name = source_path.stem
        
        if language == 'python':
            # Check common Python test patterns
            patterns = [
                source_dir / f'test_{source_name}.py',
                Path('tests') / source_dir / f'test_{source_name}.py',
                Path('test') / source_dir / f'test_{source_name}.py',
                source_dir / f'{source_name}_test.py',
            ]
        elif language == 'typescript':
            # Check TypeScript/JavaScript patterns
            ext = source_path.suffix
            patterns = [
                source_dir / f'{source_name}.test{ext}',
                source_dir / f'{source_name}.spec{ext}',
                source_dir / '__tests__' / f'{source_name}.test{ext}',
                Path('tests') / source_dir / f'{source_name}.test{ext}',
            ]
        elif language == 'go':
            # Go convention: <name>_test.go in same directory
            patterns = [
                source_dir / f'{source_name}_test.go',
            ]
        else:
            return None
        
        # Return first existing file
        for pattern in patterns:
            test_path = self.repo_path / pattern
            if test_path.exists():
                return str(pattern)
        
        return None
    
    def _parse_coverage(self, output: str, file_ext: str) -> float:
        """Parse coverage percentage from test output"""
        import re
        
        if file_ext == '.py':
            # Parse pytest-cov output: "TOTAL   100   20    80%"
            match = re.search(r'TOTAL\s+\d+\s+\d+\s+(\d+)%', output)
            if match:
                return float(match.group(1))
        
        elif file_ext in ['.ts', '.tsx', '.js', '.jsx']:
            # Parse Jest coverage: "Statements   : 80% ( 8/10 )"
            match = re.search(r'Statements\s+:\s+(\d+\.?\d*)%', output)
            if match:
                return float(match.group(1))
        
        elif file_ext == '.go':
            # Parse Go coverage: "coverage: 80.0% of statements"
            match = re.search(r'coverage:\s+(\d+\.?\d*)%', output)
            if match:
                return float(match.group(1))
        
        return 0.0
    
    def _validate_tests(self, target_file: str) -> Dict:
        """Run validate_tests.py"""
        try:
            cmd = [
                sys.executable, 'validate_tests.py', target_file,
                '--output-dir', '.'
            ]
            result = subprocess.run(
                cmd, cwd=self.repo_path, capture_output=True, text=True
            )
            
            # Parse validation output
            conflicts = 0
            action_file = None
            
            for line in result.stdout.splitlines():
                if 'CONFLICTING TEST GROUP' in line:
                    conflicts += 1
                elif 'Action file saved:' in line:
                    action_file = line.split(':')[1].strip()
            
            return {
                'success': result.returncode == 0,
                'conflicts': conflicts,
                'action_file': action_file,
                'output': result.stdout
            }
            
        except Exception as e:
            print(f"✗ Validation failed: {e}")
            return {'success': False, 'conflicts': -1, 'action_file': None}
    
    def _cleanup_tests(self, action_file: Optional[str]) -> Dict:
        """Run cleanup_tests.py"""
        if not action_file:
            return {'success': False, 'error': 'No action file provided'}
        
        try:
            cmd = [sys.executable, 'cleanup_tests.py', action_file]
            result = subprocess.run(
                cmd, cwd=self.repo_path, capture_output=True, text=True
            )
            
            return {
                'success': result.returncode == 0,
                'output': result.stdout
            }
            
        except Exception as e:
            print(f"✗ Cleanup failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _augment_tests(self, target_file: str) -> Dict:
        """Run test augmentation (currently done by TDD pipeline step 1)"""
        try:
            # Detect language from file extension
            file_ext = Path(target_file).suffix.lower()
            
            # Map file extensions to prompt files
            prompt_map = {
                '.py': 'prompts/generate-unit-tests-python.md',
                '.ts': 'prompts/generate-unit-tests-typescript.md',
                '.tsx': 'prompts/generate-unit-tests-typescript.md',
                '.js': 'prompts/generate-unit-tests-javascript.md',
                '.jsx': 'prompts/generate-unit-tests-javascript.md',
                '.go': 'prompts/generate-unit-tests-go.md',
                '.java': 'prompts/generate-unit-tests-java.md',
                '.cs': 'prompts/generate-unit-tests-csharp.md',
                '.rb': 'prompts/generate-unit-tests-ruby.md',
            }
            
            # Get language-specific prompt (use absolute path)
            straf_dir = Path(__file__).parent
            prompt_rel = prompt_map.get(file_ext, 'prompts/generate-unit-tests-python.md')
            prompt_file = str(straf_dir / prompt_rel)
            
            # Check if prompt exists, if not skip
            if not Path(prompt_file).exists():
                print(f"  ⚠ No prompt template for {file_ext} files (looking for {prompt_rel})")
                print(f"  ℹ Skipping test generation for this file type")
                return {
                    'success': False,
                    'error': f'No prompt template for {file_ext}',
                    'test_failures': []
                }
            
            # Use olaf_strands_agent.py with language-specific prompt (use absolute path)
            agent_script = str(straf_dir / 'olaf_strands_agent.py')
            
            cmd = [
                sys.executable, agent_script,
                '--prompt', prompt_file,
                '--context', f'Augment tests for {target_file}',
                '--aws-profile', 'bedrock',
                '--tool-mode', 'auto',
                '--no-confirm'  # Non-interactive mode
            ]
            
            # Set environment variable to bypass tool consent
            import os
            env = os.environ.copy()
            env['BYPASS_TOOL_CONSENT'] = 'true'
            
            print(f"  Language: {file_ext} → {prompt_rel}")
            print(f"  Running: {' '.join(cmd)}")
            result = subprocess.run(
                cmd, cwd=self.repo_path, text=True, env=env
            )
            
            # Check if successful
            success = result.returncode == 0
            
            if not success:
                print(f"  ✗ Agent failed with exit code {result.returncode}")
            else:
                print(f"  ✓ Agent completed successfully")
            
            return {
                'success': success,
                'test_failures': []  # TODO: Parse test failures from output
            }
            
        except Exception as e:
            print(f"✗ Augmentation failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _fix_bugs(self, target_file: str) -> Dict:
        """Run bug fixing pipeline"""
        try:
            # Set environment to bypass agent confirmations
            import os
            env = os.environ.copy()
            env['BYPASS_TOOL_CONSENT'] = 'true'
            
            cmd = [sys.executable, 'test_driven_bug_fixing.py', target_file]
            result = subprocess.run(
                cmd, cwd=self.repo_path, capture_output=True, text=True, env=env
            )
            
            return {
                'success': result.returncode == 0,
                'fixed': [],  # TODO: Parse fixed bugs from output
                'output': result.stdout
            }
            
        except Exception as e:
            print(f"✗ Bug fixing failed: {e}")
            return {'success': False, 'error': str(e)}


def main():
    parser = argparse.ArgumentParser(
        description='Risk-based test augmentation pipeline'
    )
    parser.add_argument(
        'repo_path',
        type=Path,
        nargs='?',
        default=Path.cwd(),
        help='Repository path (default: current directory)'
    )
    parser.add_argument(
        '--language',
        choices=['typescript', 'javascript', 'python', 'auto'],
        default='auto',
        help='Programming language (default: auto-detect)'
    )
    parser.add_argument(
        '--coverage-threshold',
        type=float,
        default=80.0,
        help='Coverage threshold percentage (default: 80.0)'
    )
    parser.add_argument(
        '--max-files',
        type=int,
        default=5,
        help='Maximum number of files to process (default: 5)'
    )
    parser.add_argument(
        '--no-interactive',
        action='store_true',
        help='Run in non-interactive mode (no user prompts)'
    )
    parser.add_argument(
        '--skip-branch',
        action='store_true',
        help='Skip branch creation (work on current branch)'
    )
    parser.add_argument(
        '--session-id',
        type=str,
        help='Custom session ID (default: timestamp)'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Risk-Based Test Augmentation Pipeline".center(60))
    print("=" * 60)
    
    # Initialize workflow manager
    workflow = WorkflowManager(args.repo_path, session_id=args.session_id)
    
    # Create branch at the beginning
    if not args.skip_branch:
        workflow.create_branch()
    
    # Create language adapter
    language_adapter = None
    if args.language != 'auto':
        if args.language == 'typescript':
            language_adapter = TypeScriptAdapter(args.repo_path)
        elif args.language == 'javascript':
            language_adapter = JavaScriptAdapter(args.repo_path)
        # Add more language adapters as needed
    
    # Step 1-3: Risk analysis
    workflow.logger.info("Starting risk analysis")
    risk_analyzer = RiskAnalyzer(args.repo_path)
    hotspots = risk_analyzer.get_hotspots()
    bug_prone = risk_analyzer.get_bug_prone_files()
    ranked_files = risk_analyzer.combine_risk_scores(hotspots, bug_prone)
    
    # Step 4: Coverage filtering
    workflow.logger.info("Filtering by coverage threshold")
    coverage_analyzer = CoverageAnalyzer(args.repo_path)
    files_to_process = coverage_analyzer.filter_by_coverage(
        ranked_files, args.coverage_threshold
    )
    
    if not files_to_process:
        workflow.logger.info("All files have adequate test coverage")
        workflow.finalize(total_scheduled=0)
        print("\n✓ All files have adequate test coverage!")
        return 0
    
    # Limit to max files
    files_to_process = files_to_process[:args.max_files]
    
    # Warn about large files but DON'T skip them
    # Large files are often the ones that MOST need refactoring, which requires good tests
    for file_info in files_to_process:
        file_path = args.repo_path / file_info['file']
        if file_path.exists():
            line_count = len(file_path.read_text(errors='ignore').splitlines())
            if line_count > 2000:
                print(f"⚠ Warning: {file_info['file']} is large ({line_count} lines)")
                print(f"  → LLM will be instructed to split tests into separate files")
    workflow.logger.info(f"Processing {len(files_to_process)} files")
    
    # Step 5: Run test pipeline for each file
    pipeline = TestPipeline(
        args.repo_path, 
        interactive=not args.no_interactive,
        language_adapter=language_adapter,
        workflow_manager=workflow
    )
    
    for i, file_info in enumerate(files_to_process, 1):
        file_path = file_info['file']
        
        workflow.start_file_processing(file_path)
        
        print(f"\n{'='*60}")
        print(f"Processing file {i}/{len(files_to_process)}: {file_path}")
        print(f"{'='*60}")
        
        # Track cycles for this file
        cycle = 0
        success = False
        details = {'start_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        while cycle < WorkflowManager.MAX_FIX_CYCLES:
            cycle += 1
            
            if not workflow.increment_cycle(file_path):
                # Exceeded max cycles
                details['error'] = f'Exceeded max cycles ({WorkflowManager.MAX_FIX_CYCLES})'
                break
            
            try:
                result = pipeline.run_pipeline(file_path, file_info)
                
                # Log result details
                details.update({
                    'validation_passed': result.get('validation_passed', False),
                    'cleanup_performed': result.get('cleanup_performed', False),
                    'augmentation_completed': result.get('augmentation_completed', False),
                    'tests_generated': result.get('tests_generated', 0),
                    'bugs_found': result.get('bugs_found', []),
                    'bugs_fixed': result.get('bugs_fixed', []),
                    'baseline_coverage': result.get('baseline_coverage', 0.0),
                    'final_coverage': result.get('final_coverage', 0.0),
                    'coverage_improvement': result.get('coverage_improvement', 0.0)
                })
                
                # Check if successful (all tests pass)
                if result.get('augmentation_completed') and not result.get('bugs_found'):
                    success = True
                    break
                
                # If bugs found and not fixed
                if result.get('bugs_found') and not result.get('bugs_fixed'):
                    # In non-interactive mode, accept partial success (tests created but may not pass)
                    if args.no_interactive:
                        workflow.logger.warning(f"Tests created but failing - continuing (non-interactive mode)")
                        success = result.get('augmentation_completed', False)
                        break
                    else:
                        # Interactive mode: retry to fix bugs
                        workflow.logger.warning(f"Bugs found but not fixed, attempting cycle {cycle + 1}")
                        continue
                
                # If all bugs fixed, success
                if result.get('bugs_fixed'):
                    success = True
                    break
            
            except Exception as e:
                workflow.logger.error(f"Error processing {file_path}: {e}")
                details['error'] = str(e)
                break
        
        # Complete file processing
        workflow.complete_file_processing(file_path, success, details)
    
    # Finalize workflow
    workflow.finalize(total_scheduled=len(files_to_process))
    
    # Print coverage improvement summary
    print("\n" + "="*60)
    print("COVERAGE IMPROVEMENT SUMMARY")
    print("="*60)
    
    successful_files = [f for f in workflow.files_processed if f.get('status') == 'completed']
    
    if successful_files:
        print(f"\nSuccessfully processed {len(successful_files)} files:\n")
        
        total_baseline = 0
        total_final = 0
        
        for file_info in successful_files:
            file_path = file_info['file_path']
            baseline = file_info['details'].get('baseline_coverage', 0.0)
            final = file_info['details'].get('final_coverage', 0.0)
            improvement = file_info['details'].get('coverage_improvement', 0.0)
            
            total_baseline += baseline
            total_final += final
            
            # Color code the improvement
            if improvement > 10:
                status = "🚀 MAJOR"
            elif improvement > 5:
                status = "✓ GOOD"
            elif improvement > 0:
                status = "~ MINOR"
            else:
                status = "✗ NONE"
            
            print(f"  {status:12} {file_path}")
            print(f"              {baseline:5.1f}% → {final:5.1f}% (+{improvement:5.1f}%)")
        
        # Calculate averages
        avg_baseline = total_baseline / len(successful_files)
        avg_final = total_final / len(successful_files)
        avg_improvement = avg_final - avg_baseline
        
        print(f"\n{'='*60}")
        print(f"AVERAGE PER FILE:")
        print(f"  Baseline:    {avg_baseline:5.1f}%")
        print(f"  Final:       {avg_final:5.1f}%")
        print(f"  Improvement: +{avg_improvement:5.1f}%")
        print(f"{'='*60}")
    else:
        print("\nNo files were successfully processed")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
