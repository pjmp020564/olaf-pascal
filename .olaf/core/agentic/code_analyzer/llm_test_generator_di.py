#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LLM-based Test Generator with DI - Step 7 (Enhanced)

Two-phase approach:
1. Phase 1: Generate DI interfaces for testability
2. Phase 2: Generate tests using those DI interfaces
"""

import json
import subprocess
import sys
from pathlib import Path

# Ensure UTF-8 output on Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
import subprocess
import sys
from pathlib import Path


def call_copilot_api(message, vendor="copilot", family="claude-sonnet-4.5"):
    """Call the localhost:3000 Copilot API using PowerShell."""
    temp_file = Path("temp_prompt.json")
    
    body = {
        "message": message,
        "vendor": vendor,
        "family": family
    }
    
    try:
        with open(temp_file, 'w', encoding='utf-8') as f:
            json.dump(body, f)
        
        # Convert WSL path to Windows path for PowerShell
        wsl_path = str(temp_file.absolute())
        if wsl_path.startswith('/mnt/'):
            parts = wsl_path.split('/')
            drive = parts[2].upper()
            rest = '/'.join(parts[3:])
            win_path = f"{drive}:/{rest}"
        else:
            win_path = wsl_path
        
        ps_command = f"""
        $body = Get-Content -Path '{win_path}' -Raw
        $response = Invoke-RestMethod -Uri 'http://localhost:3000/chat' -Method Post -ContentType 'application/json' -Body $body
        $response.response
        """.strip()
        
        result = subprocess.run(
            ["powershell.exe", "-Command", ps_command],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if temp_file.exists():
            temp_file.unlink()
        
        if result.returncode != 0:
            print(f"Error calling API: {result.stderr}")
            return None
        
        output = result.stdout.strip()
        return output if output else None
        
    except subprocess.TimeoutExpired:
        print("API call timed out")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        if temp_file.exists():
            temp_file.unlink()


def read_go_file(file_path):
    """Read a Go file and return its content."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return None


def generate_di_interfaces(go_file_path, source_dir):
    """
    Phase 1: Generate DI interfaces for a Go file.
    Returns the refactored code with interfaces.
    """
    print(f"\n{'='*80}")
    print(f"Phase 1: Generating DI Interfaces for {go_file_path.name}")
    print(f"{'='*80}\n")
    
    source_code = read_go_file(go_file_path)
    if not source_code:
        return None
    
    prompt = f"""You are a Go refactoring expert. Analyze this Go code and refactor it to use Dependency Injection for testability.

SOURCE FILE: {go_file_path.name}
```go
{source_code}
```

TASK:
1. Identify all external dependencies (file I/O, network calls, git commands, database, etc.)
2. Create Go interfaces for these dependencies
3. Refactor the code to accept these interfaces as parameters (function arguments or struct fields)
4. Ensure the original functionality is preserved

OUTPUT FORMAT:
Return ONLY the refactored Go code with:
- Interface definitions at the top (after imports)
- Functions refactored to accept interfaces as parameters
- No markdown formatting, just pure Go code
- Include the package declaration and all imports

EXAMPLE PATTERN:
```go
package config

import "os"

// FileReader interface for file operations
type FileReader interface {{
    ReadFile(path string) ([]byte, error)
}}

// OsFileReader implements FileReader using os package
type OsFileReader struct {{}}

func (o *OsFileReader) ReadFile(path string) ([]byte, error) {{
    return os.ReadFile(path)
}}

// Original function refactored to accept interface
func loadSeedFile(path string, reader FileReader) (*Seed, error) {{
    data, err := reader.ReadFile(path)
    // ... rest of logic
}}
```

Now refactor the code:
"""
    
    print("🤖 Asking LLM to generate DI interfaces...")
    response = call_copilot_api(prompt)
    
    if not response:
        print("❌ Failed to get LLM response")
        return None
    
    # Remove markdown code blocks if present
    code = response.strip()
    if code.startswith('```'):
        lines = code.split('\n')
        # Remove first line (```go or ```)
        lines = lines[1:]
        # Remove last line if it's ```
        if lines and lines[-1].strip() == '```':
            lines = lines[:-1]
        code = '\n'.join(lines)
    
    return code


def generate_tests_with_di(go_file_path, refactored_code, source_dir):
    """
    Phase 2: Generate tests using the DI interfaces.
    """
    print(f"\n{'='*80}")
    print(f"Phase 2: Generating Tests for {go_file_path.name}")
    print(f"{'='*80}\n")
    
    prompt = f"""You are a Go testing expert. Generate comprehensive tests for this refactored Go code that uses Dependency Injection.

REFACTORED CODE: {go_file_path.name}
```go
{refactored_code}
```

TASK:
Generate comprehensive tests that:
1. Create mock implementations of all interfaces
2. Test all functions using the mocks
3. Test both success and error cases
4. Use table-driven tests where appropriate
5. Ensure good code coverage

OUTPUT FORMAT:
Return ONLY the test file code:
- Package declaration (same package as source)
- Import "testing" and other needed packages
- Mock struct implementations of interfaces
- Test functions using the mocks
- No markdown formatting, just pure Go code

EXAMPLE PATTERN:
```go
package config

import (
    "errors"
    "testing"
)

// MockFileReader for testing
type MockFileReader struct {{
    ReadFileFunc func(path string) ([]byte, error)
}}

func (m *MockFileReader) ReadFile(path string) ([]byte, error) {{
    if m.ReadFileFunc != nil {{
        return m.ReadFileFunc(path)
    }}
    return nil, errors.New("not implemented")
}}

func TestLoadSeedFile(t *testing.T) {{
    tests := []struct {{
        name    string
        path    string
        reader  FileReader
        want    *Seed
        wantErr bool
    }}{{
        {{
            name: "success",
            path: "test.json",
            reader: &MockFileReader{{
                ReadFileFunc: func(path string) ([]byte, error) {{
                    return []byte(`{{"Organization":"org"}}`), nil
                }},
            }},
            want: &Seed{{Organization: "org"}},
            wantErr: false,
        }},
        {{
            name: "file read error",
            path: "missing.json",
            reader: &MockFileReader{{
                ReadFileFunc: func(path string) ([]byte, error) {{
                    return nil, errors.New("file not found")
                }},
            }},
            want: nil,
            wantErr: true,
        }},
    }}
    
    for _, tt := range tests {{
        t.Run(tt.name, func(t *testing.T) {{
            got, err := loadSeedFile(tt.path, tt.reader)
            if (err != nil) != tt.wantErr {{
                t.Errorf("loadSeedFile() error = %v, wantErr %v", err, tt.wantErr)
                return
            }}
            // ... assertions
        }})
    }}
}}
```

Now generate the tests:
"""
    
    print("🤖 Asking LLM to generate tests with DI...")
    response = call_copilot_api(prompt)
    
    if not response:
        print("❌ Failed to get LLM response")
        return None
    
    # Remove markdown code blocks if present
    code = response.strip()
    if code.startswith('```'):
        lines = code.split('\n')
        lines = lines[1:]
        if lines and lines[-1].strip() == '```':
            lines = lines[:-1]
        code = '\n'.join(lines)
    
    return code


def read_text_file(file_path):
    """Read a text file (UTF-8)."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return None


def generate_ts_tests(ts_file_path: Path, source_code: str, shim_import: str = None) -> str:
    """Generate Mocha+Sinon TypeScript tests for a TS/JS file using the LLM.
    If shim_import is provided, instruct the LLM to import the DI shim from that module instead of the original file.
    """
    print(f"\n{'='*80}")
    print(f"Generating TS tests for: {ts_file_path.name}")
    print(f"{'='*80}\n")

    import_instructions = (
        f"Import the system under test from '{shim_import}' (a DI shim module) instead of the original file."
        if shim_import else
        "Import the system under test from a relative path to the module under test."
    )

    prompt = f"""You are a TypeScript testing expert. Generate comprehensive Mocha + Chai + Sinon unit tests for the following TypeScript module.\n\nABSOLUTE RULES (must follow all):\n- Output ONLY a single complete TypeScript test file. No markdown fences. No prose.\n- Use Mocha (describe/it), Chai expect assertions, and Sinon for stubs/mocks. Use chai-as-promised for async assertions.\n- {import_instructions} Tests MUST import ONLY from the DI shim, never the original source or other project files.\n- Do NOT import any project-internal modules (types/utils/config). If a type is needed (e.g., Logger, InstallationScope), declare a minimal local interface/type in the test itself.\n- No Jest APIs anywhere.\n- No global stubbing of built-ins or Node modules. Inject fakes via the DI shim factory, and stub methods on those fakes.\n- Prefer Promise-based stubs: use resolves/rejects. Do NOT use yields/callback stubs.\n- Make tests deterministic and self-contained; avoid relying on environment, timers, or filesystem.\n- Keep assertions faithful to existing behavior; do not reorder or coerce outputs beyond what assertions require.\n\nSETUP ASSUMPTIONS:\n- chai-as-promised is already registered globally by the runner.\n- The test runner compiles tests with an isolated tsconfig; avoid path aliases and project-relative imports.\n\nSOURCE FILE: {ts_file_path.name}\n```ts\n{source_code}\n```\n\nProduce ONLY the complete TypeScript test file content now, with proper imports (mocha, chai expect, sinon) and importing the DI shim as specified above."""

    print("🤖 Asking LLM to generate TS tests...")
    response = call_copilot_api(prompt)
    if not response:
        print("❌ Failed to get LLM response for TS tests")
        return None

    code = response.strip()
    if code.startswith('```'):
        lines = code.split('\n')
        lines = lines[1:]
        if lines and lines[-1].strip() == '```':
            lines = lines[:-1]
        code = '\n'.join(lines)

    return code


def generate_ts_di_shim(ts_file_path: Path, source_code: str, import_path_no_ext: str) -> str:
    """Ask the LLM to create a DI-friendly shim that wraps the original module and exposes injectable seams.
    The shim should import the original module from import_path_no_ext and export DI-enabled factories or functions.
    """
    print(f"\n{'='*80}")
    print(f"Generating TS DI shim for: {ts_file_path.name}")
    print(f"{'='*80}\n")

    prompt = f"""You are a TypeScript refactoring expert. Create a DI shim module for the given source file to enable easy unit testing WITHOUT modifying the original file.\n\nABSOLUTE RULES (must follow all):\n- Output ONLY the shim TypeScript code. No markdown fences. No prose.\n- Import the original implementation from '{import_path_no_ext}'. Do not import any other project files.\n- Expose exactly one clear factory function (e.g., createSut or create<FileName>) that accepts a single deps object parameter and returns the SUT.\n- The deps object must contain ALL external interactions (fs, path, axios/fetch, vscode, process env, timers, Date/now, etc.). No internal require/import fallbacks.\n- The shim must NOT perform side effects or mutate globals. It should be framework-agnostic. No Jest APIs.\n- If helper types are needed, declare tiny local interfaces/types inside the shim (do not import project types).\n- Preserve original behavior and signatures visible to callers; the shim only introduces injection seams.\n\nSOURCE FILE: {ts_file_path.name}\n```ts\n{source_code}\n```\n\nProduce ONLY the complete DI shim TypeScript code now, implementing the factory as specified and relying exclusively on injected deps for external effects."""

    print("🤖 Asking LLM to generate DI shim...")
    response = call_copilot_api(prompt)
    if not response:
        print("❌ Failed to get LLM response for DI shim")
        return None

    code = response.strip()
    if code.startswith('```'):
        lines = code.split('\n')
        lines = lines[1:]
        if lines and lines[-1].strip() == '```':
            lines = lines[:-1]
        code = '\n'.join(lines)
    return code


def process_ts_file(ts_file_path: Path, source_dir: Path) -> bool:
    """Process a TS/JS file: generate a DI shim and tests that import the shim, preserving baseline."""
    source_code = read_text_file(ts_file_path)
    if not source_code:
        return False

    # Discover project root (folder containing package.json) to place tests OUTSIDE src/test includes
    cur = source_dir
    project_root = None
    while True:
        if (cur / 'package.json').exists():
            project_root = cur
            break
        if cur.parent == cur:
            break
        cur = cur.parent
    if project_root is None:
        # Fallback: use source_dir's parent
        project_root = source_dir.parent

    # Write artifacts to a folder that is NOT included in tsconfig.test.json includes (outside src/ and test/)
    dest_dir = project_root / "generated-tests"
    try:
        dest_dir.mkdir(parents=True, exist_ok=True)
        # Compute import path from generated-tests to the original module (no extension)
        rel_path = ts_file_path.with_suffix('')
        try:
            rel_from_dest = rel_path.relative_to(dest_dir)
            import_path_no_ext = f"./{rel_from_dest.as_posix()}"
        except ValueError:
            # If not a subpath, compute a relative path
            import os
            import_path_no_ext = Path(os.path.relpath(rel_path, dest_dir)).as_posix()

        # 1) Generate and write the DI shim
        shim_code = generate_ts_di_shim(ts_file_path, source_code, import_path_no_ext)
        if not shim_code:
            return False
        shim_path = dest_dir / f"{ts_file_path.stem}.di.ts"
        with open(shim_path, 'w', encoding='utf-8') as f:
            f.write(shim_code)
        print(f"✅ Wrote DI shim to: {shim_path}")

        # 2) Generate and write tests that import the shim
        test_code = generate_ts_tests(ts_file_path, source_code, shim_import=f"./{ts_file_path.stem}.di")
        if not test_code:
            return False
        test_path = dest_dir / f"{ts_file_path.stem}.generated.test.ts"
        with open(test_path, 'w', encoding='utf-8') as f:
            f.write(test_code)
        print(f"✅ Wrote generated TS test to: {test_path}")
        print("(Note: generated-tests is outside src/ and test/; tsconfig.test.json doesn't include it, preserving baseline)")
        return True
    except Exception as e:
        print(f"❌ Failed to write generated TS test: {e}")
        return False


def find_repo_root(start_dir: Path) -> Path:
    cur = start_dir
    while True:
        if (cur / '.git').exists():
            return cur
        if cur.parent == cur:
            return None
        cur = cur.parent


def list_untracked_files(repo_root: Path) -> list:
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_root), "ls-files", "--others", "--exclude-standard"],
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode != 0:
            return []
        files = [repo_root / Path(p.strip()) for p in result.stdout.splitlines() if p.strip()]
        return files
    except Exception:
        return []


def process_file(go_file_path, source_dir):
    """Process a single Go file: generate DI, then generate tests."""
    
    # Phase 1: Generate DI interfaces
    refactored_code = generate_di_interfaces(go_file_path, source_dir)
    
    if not refactored_code:
        print(f"❌ Failed to generate DI for {go_file_path.name}")
        return False
    
    # Write refactored code to a new file (keep original for comparison)
    di_file_path = go_file_path.parent / f"{go_file_path.stem}_di.go"
    try:
        with open(di_file_path, 'w', encoding='utf-8') as f:
            f.write(refactored_code)
        print(f"✅ Wrote DI version to: {di_file_path.name}")
    except Exception as e:
        print(f"❌ Failed to write DI file: {e}")
        return False
    
    # Phase 2: Generate tests using the DI code
    test_code = generate_tests_with_di(go_file_path, refactored_code, source_dir)
    
    if not test_code:
        print(f"❌ Failed to generate tests for {go_file_path.name}")
        return False
    
    # Write test file
    test_file_path = go_file_path.parent / f"{go_file_path.stem}_di_test.go"
    try:
        with open(test_file_path, 'w', encoding='utf-8') as f:
            f.write(test_code)
        print(f"✅ Wrote test file to: {test_file_path.name}")
        return True
    except Exception as e:
        print(f"❌ Failed to write test file: {e}")
        return False


def main():
    """Main entry point."""
    script_dir = Path(__file__).parent
    structure_file = script_dir / "refactoring_output" / "step3_code_structure.json"
    
    with open(structure_file, 'r') as f:
        structure = json.load(f)
    
    source_file = Path(structure['file'])
    source_dir = source_file.parent
    language = structure.get('language', '').lower()

    if not source_dir.exists():
        print(f"Error: {source_dir} does not exist")
        sys.exit(1)

    # Branch by language
    if language in ['go', 'golang'] or source_file.suffix == '.go':
        # Find all Go files (excluding test files and DI files)
        go_files = sorted([
            f for f in source_dir.glob("*.go")
            if not f.name.endswith("_test.go") and not f.name.endswith("_di.go")
        ])

        if not go_files:
            print(f"No Go files found in {source_dir}")
            sys.exit(1)

        print(f"\n{'='*80}")
        print(f"LLM Test Generator with DI")
        print(f"Using Copilot API (localhost:3000)")
        print(f"Model: claude-sonnet-4.5")
        print(f"{'='*80}\n")
        print(f"Source directory: {source_dir}")
        print(f"\nFound {len(go_files)} Go files:")
        for f in go_files:
            print(f"  - {f.name}")

        # Process each file
        results = {}

        for go_file in go_files:
            success = process_file(go_file, source_dir)
            results[go_file.name] = success
            print(f"\n{'='*80}\n")

        # Summary
        print("\n" + "="*80)
        print("SUMMARY")
        print("="*80)
        for file_name, success in results.items():
            status = "✅ SUCCESS" if success else "❌ FAILED"
            print(f"{status}: {file_name}")

        success_count = sum(1 for s in results.values() if s)
        print(f"\nGenerated DI + tests for {success_count}/{len(results)} files")
        print(f"\nOutput files:")
        print(f"  - *_di.go: Refactored code with DI interfaces")
        print(f"  - *_di_test.go: Tests using the DI interfaces")

    elif language in ['typescript', 'javascript'] or source_file.suffix in ['.ts', '.tsx', '.js', '.jsx']:
        # TS/JS path: iterate over newly created files (untracked) under the source directory
        print(f"\n{'='*80}")
        print(f"LLM Test Generator (TypeScript/JavaScript)")
        print(f"Using Copilot API (localhost:3000)")
        print(f"Model: claude-sonnet-4.5")
        print(f"{'='*80}\n")
        print(f"Source directory: {source_dir}")

        repo_root = find_repo_root(source_dir)
        created_files = []
        if repo_root:
            untracked = list_untracked_files(repo_root)
            # Filter to TS/JS files under the same subtree as source_dir
            allowed_ext = {'.ts', '.tsx', '.js', '.jsx'}
            for p in untracked:
                try:
                    rp = p.resolve()
                except Exception:
                    rp = p
                if rp.suffix.lower() in allowed_ext and str(rp).startswith(str(source_dir.resolve())):
                    # exclude tests we might have generated earlier
                    if not rp.name.endswith('.test.ts') and 'generated-tests' not in str(rp):
                        created_files.append(rp)

        if not created_files:
            print("No newly created TS/JS files detected under source directory (untracked). Skipping to preserve baseline.")
            print("Tip: If files were created and committed, re-run Step 8 before committing, or provide a list explicitly.")
            print("\n" + "="*80)
            print("SUMMARY")
            print("="*80)
            print("No files processed.")
            return

        print(f"\nDiscovered {len(created_files)} new TS/JS file(s):")
        for f in created_files:
            print(f"  - {f}")

        results = {}
        for f in created_files:
            ok = process_ts_file(f, f.parent)
            results[f.name] = ok
            print(f"\n{'='*80}\n")

        print("\n" + "="*80)
        print("SUMMARY")
        print("="*80)
        success_count = 0
        for name, ok in results.items():
            status = "✅ SUCCESS" if ok else "❌ FAILED"
            print(f"{status}: {name}")
            if ok:
                success_count += 1
        print(f"\nGenerated {success_count}/{len(results)} test files (written to generated-tests)")

    else:
        print(f"Language '{language}' not supported for Step 8 yet. Skipping.")
        sys.exit(0)


if __name__ == "__main__":
    main()
