#!/usr/bin/env python3
"""
LLM-based Test Fixer - Used by Step 8

When tests fail, uses LLM to fix the test code (NOT the source code).
This ensures tests match the refactored code's actual behavior.
"""

import json
import subprocess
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


def read_file_content(file_path):
    """Read a file and return its content."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {e}"


def parse_llm_fixes(llm_response, test_dir, file_extension):
    """Parse the LLM response to extract test file fixes."""
    fixes = []
    lines = llm_response.split('\n')
    current_file = None
    current_content = []
    in_code_block = False
    
    for i, line in enumerate(lines):
        # Look for file names
        if ('###' in line or '**File:' in line or '**`' in line or 'File:' in line) and f'_test.{file_extension}' in line:
            # Extract filename
            for word in line.replace('`', ' ').replace('*', ' ').replace(':', ' ').split():
                if f'_test.{file_extension}' in word or f'Test.{file_extension}' in word:
                    # Save previous file if exists
                    if current_file and current_content:
                        fixes.append({
                            'file': current_file,
                            'content': '\n'.join(current_content)
                        })
                    
                    current_file = word.strip('`*:,')
                    current_content = []
                    in_code_block = False
                    print(f"  Found test file to fix: {current_file}")
                    break
        
        # Track code blocks
        elif line.strip().startswith('```'):
            if in_code_block:
                # End of code block
                if current_file and current_content:
                    fixes.append({
                        'file': current_file,
                        'content': '\n'.join(current_content)
                    })
                    current_file = None
                    current_content = []
                in_code_block = False
            else:
                # Start of code block
                in_code_block = True
            continue
        
        # Collect code content
        elif in_code_block and current_file:
            current_content.append(line)
    
    # Save last file
    if current_file and current_content:
        fixes.append({
            'file': current_file,
            'content': '\n'.join(current_content)
        })
    
    print(f"\n  Parsed {len(fixes)} test file fix(es) from LLM response")
    return fixes


def apply_fixes(test_dir, fixes):
    """Apply the fixes suggested by LLM to test files."""
    print("\n" + "="*80)
    print("Applying test fixes...")
    print("="*80 + "\n")
    
    applied = 0
    failed = 0
    
    for fix in fixes:
        file_path = test_dir / fix['file']
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(fix['content'])
            print(f"✅ Fixed test: {fix['file']}")
            applied += 1
        except Exception as e:
            print(f"❌ Failed to fix {fix['file']}: {e}")
            failed += 1
    
    return applied, failed


def fix_failing_tests(test_dir, language, test_output, test_runner_func, max_iterations=3):
    """
    Iteratively fix failing tests using LLM.
    
    Args:
        test_dir: Directory containing test files
        language: Programming language
        test_output: Output from test run (errors)
        test_runner_func: Function to run tests (returns result dict)
        max_iterations: Maximum fix attempts
    
    Returns:
        True if tests pass, False otherwise
    """
    
    file_extensions = {
        'go': 'go',
        'python': 'py',
        'java': 'java',
        'javascript': 'js',
        'typescript': 'ts',
        'rust': 'rs',
        'csharp': 'cs',
        'ruby': 'rb',
        'php': 'php'
    }
    
    ext = file_extensions.get(language.lower(), language.lower())
    
    iteration = 0
    
    while iteration < max_iterations:
        iteration += 1
        
        print(f"\n{'#'*80}")
        print(f"# Test Fix Iteration {iteration}/{max_iterations}")
        print(f"{'#'*80}")
        
        # Read all test files
        test_pattern = f'*_test.{ext}'
        if language.lower() == 'java':
            test_pattern = f'*Test.{ext}'
        
        test_files = list(test_dir.glob(test_pattern))
        
        if not test_files:
            print(f"No test files found matching {test_pattern}")
            return False
        
        # Read source files too (for context)
        source_pattern = f'*.{ext}'
        source_files = [f for f in test_dir.glob(source_pattern) if not f.name.endswith(f'_test.{ext}') and not f.name.endswith(f'Test.{ext}')]
        
        # Build file content map
        files_content = {}
        
        print(f"\nReading {len(source_files)} source file(s) for context...")
        for f in source_files:
            files_content[f.name] = read_file_content(f)
        
        print(f"Reading {len(test_files)} test file(s)...")
        test_files_content = {}
        for f in test_files:
            test_files_content[f.name] = read_file_content(f)
        
        # Prepare prompt for LLM
        source_json = json.dumps(files_content, indent=2)
        tests_json = json.dumps(test_files_content, indent=2)
        
        prompt = f"""You are fixing FAILING TESTS in {language.upper()} code. The source code has been refactored and is CORRECT. The tests need to be updated to match the new code structure.

IMPORTANT: 
- DO NOT modify the source code - it is correct
- ONLY fix the test files to match the refactored source code
- Tests may have incorrect assumptions about function signatures, imports, or behavior

TEST FAILURES:
```
{test_output}
```

SOURCE CODE (DO NOT MODIFY):
{source_json}

TEST FILES (FIX THESE):
{tests_json}

Analyze the test failures and fix ONLY the test files. For each test file that needs changes, output:

### File: filename_test.{ext}
```{language}
<complete fixed test file content>
```

Common issues to fix:
1. Import statements (update to match new file structure)
2. Function signatures (match refactored functions)
3. Test assertions (verify correct behavior)
4. Mock setup (match new dependencies)
5. Package/module paths (update after refactoring)

Provide COMPLETE test file contents, not just snippets.
"""
        
        print("\n🤖 Asking LLM to fix failing tests...")
        
        llm_response = call_copilot_api(prompt)
        
        if not llm_response:
            print("❌ Failed to get LLM response")
            return False
        
        # Parse and apply fixes
        fixes = parse_llm_fixes(llm_response, test_dir, ext)
        
        if not fixes:
            print("⚠️  LLM didn't provide structured fixes, showing response:")
            print(llm_response[:1000])
            return False
        
        applied, failed = apply_fixes(test_dir, fixes)
        
        print(f"\nApplied {applied} test fix(es), {failed} failed")
        
        if applied == 0:
            print("⚠️  No fixes were applied, stopping")
            return False
        
        # Re-run tests to see if they pass now
        print("\n" + "="*80)
        print("Re-running tests after fixes...")
        print("="*80)
        
        test_result = test_runner_func()
        
        if test_result['success']:
            print(f"\n{'='*80}")
            print("🎉 TESTS NOW PASS!")
            print(f"{'='*80}")
            print(f"Fixed in {iteration} iteration(s)")
            return True
        else:
            print(f"\n⚠️  Tests still failing, trying again...")
            test_output = test_result.get('output', test_result.get('error', 'Unknown error'))
    
    print(f"\n{'='*80}")
    print(f"❌ Failed to fix tests after {max_iterations} iterations")
    print(f"{'='*80}")
    return False


if __name__ == "__main__":
    print("This module is meant to be imported, not run directly")
    print("Use test_runner.py for Step 8")
