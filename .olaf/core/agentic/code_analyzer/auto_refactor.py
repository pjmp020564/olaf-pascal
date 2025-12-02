"""
Auto-Refactoring Orchestrator

Complete automated refactoring pipeline:
1. Find hotspot files (git history)
2. Score files (Halstead, complexity, test coverage)  
3. Generate refactoring plan (Python analysis)
4. LLM validates plan & suggests preparation
5. LLM prepares (characterization tests, DI interfaces)
6. Python executes refactoring
7. Build & test validation (LLM fixes issues)
8. Documentation generation

Usage:
    python auto_refactor.py <repo_path> [--auto-approve] [--verbose]
"""

import sys
import json
import platform
from pathlib import Path
from typing import Dict, List, Any
import subprocess

# Ensure UTF-8 output on Windows
if platform.system() == "Windows":
    sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
    sys.stderr.reconfigure(encoding='utf-8')
else:
    # Force unbuffered output on Unix
    sys.stdout.reconfigure(line_buffering=True)

# Detect Python command (python3 on Unix, python on Windows)
PYTHON_CMD = "python" if platform.system() == "Windows" else "python3"


def _normalize_repo_path(repo_path: str) -> Path:
    """Normalize repository path so Git Bash /c/... style works on Windows."""
    # On Windows, convert MSYS-style paths like /c/Users/... to C:\Users\...
    if platform.system() == "Windows":
        if (
            len(repo_path) >= 3
            and repo_path[0] in ("/", "\\")
            and repo_path[1].isalpha()
            and repo_path[2] in ("/", "\\")
        ):
            drive = repo_path[1].upper()
            rest = repo_path[3:]
            repo_path = f"{drive}:\\" + rest.replace("/", "\\")
        # Handle Git Bash passing Windows paths without backslashes after drive, e.g. 'C:Users...'
        elif (
            len(repo_path) >= 3
            and repo_path[0].isalpha()
            and repo_path[1] == ":"
            and repo_path[2] not in ("/", "\\")
        ):
            # Insert a backslash after the drive colon and normalize slashes
            repo_path = f"{repo_path[0].upper()}:\\" + repo_path[2:].replace("/", "\\")
    return Path(repo_path).resolve()


# Import plugin system
from plugin_system import registry
import plugins  # This triggers plugin registration


class AutoRefactoringOrchestrator:
    
    def __init__(self, repo_path: str, auto_approve: bool = False, verbose: bool = False):
        self.repo_path = _normalize_repo_path(repo_path)
        self.auto_approve = auto_approve
        self.verbose = verbose
        
        # Create output directory for generated files
        self.output_dir = Path("refactoring_output")
        self.output_dir.mkdir(exist_ok=True)
        
        self.state = {
            "step": 0,
            "hotspots": [],
            "selected_file": None,
            "refactoring_plan": None,
            "baseline": None,
            "validation_result": None
        }
    
    def log(self, message: str):
        """Print verbose logging messages"""
        if self.verbose:
            print(f"[DEBUG] {message}")
    
    def run_complete_pipeline(self):
        """Execute complete 11-step refactoring pipeline"""
        
        print("="*60)
        print("  AUTOMATED REFACTORING PIPELINE")
        print("="*60)
        print(f"Repository: {self.repo_path}\n")
        
        try:
            # STEP 1: Find hotspot files
            self.step1_find_hotspots()
            
            # STEP 2: Score and rank files
            self.step2_score_files()
            
            # STEP 3: Extract code structure
            self.step3_generate_plan()
            
            # STEP 4: Baseline validation (build + tests)
            self.step4_baseline_validation()
            
            # STEP 5: LLM generates refactoring plan
            self.step5_llm_validation()
            
            # STEP 6: Mechanical extraction
            self.step6_mechanical_extraction()
            
            # STEP 7: LLM fixes build errors
            self.step7_build_fixing()
            
            # STEP 8: LLM generates DI + tests
            self.step8_di_and_tests()
            
            # STEP 9: Run tests (with fix loop)
            self.step9_test_validation()
            
            # STEP 10: Final validation (compare to baseline)
            self.step10_final_validation()
            
            # STEP 11: Generate documentation
            self.step11_generate_docs()
            
            print("\n" + "="*60)
            print("  ✅ REFACTORING COMPLETE")
            print("="*60)
            
        except Exception as e:
            print(f"\n❌ Pipeline failed at step {self.state['step']}: {e}")
            return False
        
        return True
    
    def step1_find_hotspots(self):
        """
        STEP 1: Find files modified 3+ times in last 6 months (300-5000 LOC)
        Uses: git_hotspot_analyzer plugin
        """
        self.state['step'] = 1
        print("\n" + "-"*60)
        print("STEP 1: Finding Hotspot Files")
        print("-"*60)
        
        self.log(f"Analyzing git history in: {self.repo_path}")
        self.log("Parameters: 6 months, 3+ modifications, 300-5000 LOC")
        
        # Actually call the plugin
        result = registry.run(
            "git-hotspot-analyzer",
            repo_path=str(self.repo_path),
            branch="main",
            months_back=6,
            min_modifications=3,
            min_loc=300,
            max_loc=5000,
            file_extensions=[".go", ".py", ".js", ".ts"]
        )
        
        if not result.success:
            print(f"❌ Error: {', '.join(result.errors)}")
            raise Exception(f"Hotspot analysis failed: {result.errors}")
        
        data = result.data
        hotspots = data['hotspots']
        self.state['hotspots'] = hotspots
        
        self.log(f"Raw hotspots data: {len(hotspots)} files")
        if self.verbose and hotspots:
            self.log(f"Analysis period: {data['analysis_period']}")
            self.log(f"Filters applied: {data['filters']}")
        
        print(f"✅ Found {len(hotspots)} hotspot files:")
        for h in hotspots[:10]:
            print(f"  • {h['file']} ({h['modifications']} mods, {h['loc']} LOC, {h['contributor_count']} contributors)")
        
        if len(hotspots) > 10:
            print(f"  ... and {len(hotspots) - 10} more")
        print()
    
    def step2_score_files(self):
        """
        STEP 2: Score files by:
        - Halstead metrics (comprehension difficulty)
        - Cyclomatic complexity (testability)
        - Test coverage
        """
        self.state['step'] = 2
        print("-"*60)
        print("STEP 2: Scoring Files for Refactoring Impact")
        print("-"*60)
        
        if not self.state['hotspots']:
            print("❌ No hotspots to score")
            raise Exception("No hotspots found")
        
        # Get full paths for hotspot files
        hotspot_files = [str(self.repo_path / h['file']) for h in self.state['hotspots']]
        
        self.log(f"Scoring {len(hotspot_files)} files")
        if self.verbose:
            for f in hotspot_files:
                self.log(f"  - {f}")
        
        # Actually call the plugin
        result = registry.run(
            "code-quality-scorer",
            files=hotspot_files,
            complexity_threshold=25,
            test_pattern="*_test.go"
        )
        
        if not result.success:
            print(f"❌ Error: {', '.join(result.errors)}")
            raise Exception(f"Quality scoring failed: {result.errors}")
        
        data = result.data
        scored_files = data['scored_files']
        
        self.log(f"Scored {len(scored_files)} files successfully")
        if self.verbose and len(scored_files) > 1:
            print("\n   📊 All Candidates (ranked):")
            for i, f in enumerate(scored_files[:10], 1):
                print(f"   {i}. {Path(f['file']).name} - Score: {f['refactoring_impact_score']}/100 ({f['priority']})")
            if len(scored_files) > 10:
                print(f"   ... and {len(scored_files) - 10} more\n")
        
        if not scored_files:
            print("❌ No files could be scored")
            raise Exception("Scoring produced no results")
        
        # Select highest priority file
        top_candidate = scored_files[0]
        self.state['selected_file'] = {
            "file": top_candidate['file'],
            "impact_score": top_candidate['refactoring_impact_score'],
            "priority": top_candidate['priority'],
            "halstead_difficulty": top_candidate.get('halstead', {}).get('difficulty', 0),
            "cyclomatic_complexity": top_candidate.get('complexity', {}).get('max_complexity', 0),
            "has_tests": top_candidate.get('test_coverage', {}).get('has_tests', False)
        }
        
        print(f"✅ Top candidate: {top_candidate['file']}")
        print(f"   Impact Score: {top_candidate['refactoring_impact_score']}/100 ({top_candidate['priority']})")
        if 'halstead' in top_candidate:
            print(f"   Halstead Difficulty: {top_candidate['halstead']['difficulty']}")
        if 'complexity' in top_candidate:
            print(f"   Cyclomatic Complexity: {top_candidate['complexity']['max_complexity']}")
        if 'test_coverage' in top_candidate:
            has_tests = "✅" if top_candidate['test_coverage']['has_tests'] else "❌"
            print(f"   Has Tests: {has_tests}")
        print()
    
    def step3_generate_plan(self):
        """
        STEP 3: Extract code structure (FACTS ONLY - no planning decisions)
        - For OOP languages: Use tree-sitter to extract detailed class/method structure
        - For procedural languages: Use plugin to extract function structure
        Output: JSON file with classes/functions, calls, imports, complexity
        """
        self.state['step'] = 3
        print("-"*60)
        print("STEP 3: Extracting Code Structure (Facts Only)")
        print("-"*60)
        
        file_path = self.state['selected_file']['file']
        print(f"Analyzing: {file_path}")
        
        # Detect language from file extension
        file_ext = Path(file_path).suffix.lower()
        language = None
        
        if file_ext in ['.ts', '.tsx']:
            language = 'typescript'
        elif file_ext in ['.js', '.jsx']:
            language = 'javascript'
        elif file_ext == '.go':
            language = 'go'
        elif file_ext == '.py':
            language = 'python'
        
        # Use tree-sitter analyzer for TypeScript/JavaScript
        structure = None  # Initialize structure variable
        if language in ['typescript', 'javascript']:
            print(f"Using tree-sitter class analyzer for {language}...")
            
            try:
                from typescript_class_analyzer import TypeScriptClassAnalyzer
                analyzer = TypeScriptClassAnalyzer(file_path)
                structure = analyzer.analyze()
                
                print(f"✅ Class structure extracted:")
                print(f"   File: {structure['file']}")
                print(f"   Language: {structure['language']}")
                print(f"   Total Lines: {structure['total_lines']}")
                print(f"   Total Classes: {structure['total_classes']}")
                print(f"   Total Functions: {structure['total_functions']}")
                
                # Show class details
                if structure['classes']:
                    print(f"\n   Classes:")
                    for cls in structure['classes']:
                        print(f"   • {cls['name']} - {cls['line_count']} LOC, {cls['metrics']['total_methods']} methods")
                        if cls['methods'] and len(cls['methods']) <= 5:
                            for method in cls['methods']:
                                print(f"     - {method['access_modifier']} {method['name']}() - {method['line_count']} LOC")
                        elif cls['methods']:
                            for method in cls['methods'][:3]:
                                print(f"     - {method['access_modifier']} {method['name']}() - {method['line_count']} LOC")
                            print(f"     ... and {len(cls['methods']) - 3} more methods")
                
                self.state['code_structure'] = structure
                
            except Exception as e:
                print(f"⚠️  Tree-sitter analysis failed: {e}")
                print(f"   Falling back to plugin-based extraction...")
                # Fall through to plugin-based extraction
                structure = None
        
        # Fallback: Use plugin for Go/Python or if tree-sitter failed
        if not structure or language not in ['typescript', 'javascript']:
            self.log(f"Running code-structure-extractor on: {file_path}")
            
            # Actually call the plugin
            result = registry.run(
                "code-structure-extractor",
                target_file=file_path,
                include_complexity=True
            )
            
            if not result.success:
                print(f"❌ Error: {', '.join(result.errors)}")
                raise Exception(f"Structure extraction failed: {result.errors}")
            
            structure = result.data
            self.state['code_structure'] = structure
            
            self.log(f"Structure data keys: {list(structure.keys())}")
            if self.verbose:
                self.log(f"Functions extracted: {len(structure.get('functions', []))}")
                self.log(f"Call graph edges: {len(structure.get('call_graph', {}))}")
                self.log(f"Total imports: {structure.get('imports', {}).get('total', 0)}")
            
            print(f"✅ Structure extracted:")
            print(f"   File: {structure['file']}")
            print(f"   Language: {structure['language']}")
            print(f"   Total Lines: {structure['total_lines']}")
            print(f"   Total Functions: {structure['total_functions']}")
            print(f"   Public API: {len(structure['public_api'])} functions")
            print(f"   Internal Helpers: {len(structure['internal_helpers'])} functions")
            
            # Show function details
            if structure['functions']:
                print(f"\n   Functions:")
                for func in structure['functions'][:5]:
                    visibility = "PUBLIC" if func['is_public'] else "internal"
                    complexity = func.get('complexity', {}).get('cyclomatic', '?')
                    print(f"   • {func['name']} [{visibility}] - {func['line_count']} LOC, complexity {complexity}")
                
                if len(structure['functions']) > 5:
                    print(f"   ... and {len(structure['functions']) - 5} more")
        
        # Write to file for LLM to consume in Step 5
        output_file = self.output_dir / "step3_code_structure.json"
        import json
        with open(output_file, 'w') as f:
            json.dump(structure, f, indent=2)
        
        print(f"\n   📄 Saved structure to: {output_file}")
        print(f"   → This will be used by Step 5 for refactoring plan generation")
        
        print()
    
    def step4_baseline_validation(self):
        """
        STEP 4: Baseline validation - verify build and tests BEFORE refactoring
        Establishes baseline to ensure we don't break working code
        """
        self.state['step'] = 4
        print("-"*60)
        print("STEP 4: Baseline Validation")
        print("-"*60)
        
        # Call the baseline validator
        result = subprocess.run(
            [PYTHON_CMD, "baseline_validator.py"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=Path(__file__).parent
        )
        
        # Show the output
        print(result.stdout)
        
        if result.returncode != 0:
            print(f"❌ Baseline validation failed:")
            if result.stderr:
                print(result.stderr)
            raise Exception("Step 4 failed: Baseline validation error - code doesn't build or tests fail")
        
        print(f"✅ Baseline established")
        print()
    
    def step5_llm_validation(self):
        """
        STEP 5: LLM generates refactoring plan from structure
        Intelligently selects refactoring approach based on code structure:
        - If classes detected: Use class-based refactoring
        - If only functions: Use function-based refactoring
        - Let LLM decide based on actual code organization
        """
        self.state['step'] = 5
        print("-"*60)
        print("STEP 5: LLM Generates Refactoring Plan")
        print("-"*60)
        
        # Analyze the code structure to determine refactoring approach
        structure_file = self.output_dir / "step3_code_structure.json"
        
        if not structure_file.exists():
            raise Exception("Step 3 structure file not found. Run Step 3 first.")
        
        import json
        with open(structure_file, 'r') as f:
            structure = json.load(f)
        
        language = structure.get('language', '').lower()
        source_file = structure.get('file', '')
        
        # Intelligently detect refactoring approach based on code structure
        has_classes = structure.get('total_classes', 0) > 0 or len(structure.get('classes', [])) > 0
        has_functions = structure.get('total_functions', 0) > 0 or len(structure.get('functions', [])) > 0
        
        # Decision logic based on actual code structure
        if has_classes:
            approach = "class-based"
            print(f"📋 Detected: {structure.get('total_classes', 0)} classes")
            print(f"   Using class-based refactoring analysis")
            
            structure_file_path = self.output_dir / "step3_code_structure.json"
            output_plan = self.output_dir / "step5_refactoring_plan.md"
            result = subprocess.run(
                [PYTHON_CMD, "class_refactor_planner.py", str(structure_file_path), str(output_plan)],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                cwd=Path(__file__).parent
            )
        elif has_functions:
            approach = "function-based"
            print(f"📋 Detected: {structure.get('total_functions', 0)} functions (no classes)")
            print(f"   Using function-based refactoring analysis")
            
            result = subprocess.run(
                [PYTHON_CMD, "llm_refactoring_planner.py"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                cwd=Path(__file__).parent
            )
        else:
            print(f"⚠️  No functions or classes detected - file may not need refactoring")
            raise Exception("No refactorable code structures found")
        
        if result.returncode != 0:
            print(f"❌ LLM planner failed:")
            print(result.stdout)
            print(result.stderr)
            raise Exception("Step 5 failed: LLM refactoring planner error")
        
        # Show the output
        print(result.stdout)
        
        # Update state
        plan_file = self.output_dir / "step5_refactoring_plan.md"
        self.state['llm_plan'] = {
            "status": "GENERATED",
            "plan_file": str(plan_file)
        }
        
        print(f"✅ Refactoring plan generated by LLM")
        print(f"   📄 Saved to: {plan_file}")
        print()
    
    def step6_mechanical_extraction(self):
        """
        STEP 6: Execute refactoring based on approach decided in Step 5
        
        For FUNCTION-BASED refactoring (Go, Python procedural):
        - Mechanical extraction: Python tool cuts/pastes functions to new files
        
        For CLASS-BASED refactoring (TypeScript, Java, OOP):
        - LLM-assisted refactoring: LLM extracts and refactors classes/methods
        
        Both approaches may break the build - that's expected!
        Step 7 will fix any build errors.
        """
        self.state['step'] = 6
        print("-"*60)
        print("STEP 6: Execute Refactoring")
        print("-"*60)
        
        # Check language and approach from step 3 output
        structure_file = Path(__file__).parent / "refactoring_output" / "step3_code_structure.json"
        if not structure_file.exists():
            raise Exception("Step 3 structure file not found")
            
        import json
        with open(structure_file, 'r') as f:
            structure = json.load(f)
        
        has_classes = structure.get('total_classes', 0) > 0 or len(structure.get('classes', [])) > 0
        language = structure.get('language', '').lower()
        
        # Check if Step 5 said "NO_REFACTORING_NEEDED"
        plan_file = Path(__file__).parent / "refactoring_output" / "step5_refactoring_plan.md"
        if plan_file.exists():
            with open(plan_file, 'r', encoding='utf-8') as f:
                plan_content = f.read()
            
            if "NO_REFACTORING_NEEDED" in plan_content:
                print("⏭️  LLM determined refactoring is not beneficial")
                print("   See Step 5 output for details")
                print(f"✅ Step 6 skipped per LLM recommendation")
                print()
                return
        
        # Execute appropriate refactoring approach
        if has_classes:
            print(f"📦 Executing CLASS-BASED refactoring with LLM assistance")
            print(f"   Language: {language}")
            print(f"   This will extract and reorganize classes/methods")
            # TODO: Implement class-based refactoring tool
            # For now, skip and let Step 7 handle it
            print("⚠️  Class-based mechanical refactoring not yet implemented")
            print("   Step 7 will handle refactoring with LLM assistance")
            print()
        else:
            print(f"⚙️  Executing FUNCTION-BASED mechanical extraction")
            print(f"   Language: {language}")
            print(f"   This will cut/paste functions to new files")
            
            # Call the function extractor
            result = subprocess.run(
                [PYTHON_CMD, "function_extractor.py"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                cwd=Path(__file__).parent
            )
            
            if result.returncode != 0:
                print(f"❌ Function extraction failed:")
                print(result.stdout)
                print(result.stderr)
                raise Exception("Step 6 failed: Function extraction error")
            
            # Show the output
            print(result.stdout)
            
            print(f"✅ Functions extracted to source directory")
            print()
    
    def step7_build_fixing(self):
        """
        STEP 7: LLM-based build fixing and refactoring completion
        
        For FUNCTION-BASED refactoring:
        - Fixes build errors from mechanical extraction (imports, references, etc.)
        
        For CLASS-BASED refactoring:
        - Performs the actual refactoring (extract classes/methods)
        - Fixes any resulting build errors
        
        This is a unified step that ensures code compiles after refactoring.
        """
        self.state['step'] = 7
        print("-"*60)
        print("STEP 7: LLM Build Fixing Loop")
        print("-"*60)
        
        # Call the real LLM build fixer
        result = subprocess.run(
            [PYTHON_CMD, "llm_build_fixer.py"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=Path(__file__).parent
        )
        
        if result.returncode != 0:
            print(f"❌ Build fixer failed:")
            print(result.stdout)
            print(result.stderr)
            raise Exception("Step 6 failed: Build fixing error")
        
        # Show the output
        print(result.stdout)
        
        print(f"✅ Build errors fixed by LLM")
        print()
    
    def step8_di_and_tests(self):
        """
        STEP 8: LLM generates DI interfaces and tests
        Two-phase process:
        1. Generate DI interfaces for each file
        2. Generate tests using those interfaces
        Calls llm_test_generator_di.py which uses localhost:3000 API
        """
        self.state['step'] = 8
        print("-"*60)
        print("STEP 8: LLM DI Interface & Test Generation")
        print("-"*60)
        
        # Call the two-phase test generator with DI
        result = subprocess.run(
            [PYTHON_CMD, "llm_test_generator_di.py"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=Path(__file__).parent
        )
        
        if result.returncode != 0:
            print(f"❌ Test generator failed:")
            print(result.stdout)
            print(result.stderr)
            raise Exception("Step 7 failed: Test generation error")
        
        # Show the output
        print(result.stdout)
        
        print(f"✅ DI interfaces and tests generated by LLM")
        print()
    
    def step9_test_validation(self):
        """
        STEP 9: Run tests to validate refactoring
        Language-agnostic test runner that detects language and runs appropriate tests
        Includes LLM-based test fixing loop if tests fail
        """
        self.state['step'] = 9
        print("-"*60)
        print("STEP 9: Test Validation")
        print("-"*60)
        
        # Call the universal test runner
        result = subprocess.run(
            [PYTHON_CMD, "test_runner.py"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=Path(__file__).parent
        )
        
        # Show the output (test runner prints its own results)
        print(result.stdout)
        
        if result.returncode != 0:
            print(f"⚠️  Tests failed or encountered errors")
            if result.stderr:
                print(result.stderr)
            # Don't raise exception - let pipeline continue to show results
        else:
            print(f"✅ All tests passed")
        
        print()
    
    def step10_final_validation(self):
        """
        STEP 10: Final build and test validation against baseline
        Runs final build, runs all tests, compares against baseline from Step 4
        Fails pipeline if regressions detected
        """
        self.state['step'] = 10
        print("-"*60)
        print("STEP 10: Final Validation (Compare to Baseline)")
        print("-"*60)
        
        # Call final_validator.py to run final build, tests, and compare to baseline
        result = subprocess.run(
            [PYTHON_CMD, "final_validator.py"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=Path(__file__).parent
        )
        
        # Show the output
        print(result.stdout)
        
        if result.returncode != 0:
            print(f"❌ Final validation FAILED - Regressions detected!")
            if result.stderr:
                print(result.stderr)
            raise Exception("Step 10 failed: Refactoring introduced regressions")
        
        print(f"✅ Final validation passed - No regressions detected")
        print()
    
    def step11_generate_docs(self):
        """
        STEP 11: Generate comprehensive documentation
        Phase 1: Add inline comments to refactored code
        Phase 2: Generate technical documentation (Docs/Technical/)
        Phase 3: Generate functional documentation (Docs/Functional/)
        """
        self.state['step'] = 11
        print("-"*60)
        print("STEP 11: Documentation Generation")
        print("-"*60)
        
        # Call the documentation generator
        result = subprocess.run(
            [PYTHON_CMD, "doc_generator.py"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=Path(__file__).parent
        )
        
        # Show the output
        print(result.stdout)
        
        if result.returncode != 0:
            print(f"⚠️  Documentation generation encountered issues")
            if result.stderr:
                print(result.stderr)
        else:
            print(f"✅ All documentation generated successfully")
        
        print()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    repo_path = sys.argv[1]
    auto_approve = "--auto-approve" in sys.argv
    verbose = "--verbose" in sys.argv
    
    if verbose:
        print("[DEBUG] Verbose mode enabled")
        print(f"[DEBUG] Repository: {repo_path}")
        print(f"[DEBUG] Auto-approve: {auto_approve}")
    
    orchestrator = AutoRefactoringOrchestrator(repo_path, auto_approve, verbose)
    success = orchestrator.run_complete_pipeline()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
