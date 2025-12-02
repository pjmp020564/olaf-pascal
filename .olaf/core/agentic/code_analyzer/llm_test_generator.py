#!/usr/bin/env python3
"""
LLM-based Test Generator for Step 7
Uses the Copilot API (localhost:3000) to generate characterization tests
for refactored Go files one at a time.
"""

import json
import os
import subprocess
import sys
from pathlib import Path


def call_copilot_api(message, vendor="copilot", family="gpt-4"):
    """Call the localhost:3000 Copilot API using PowerShell."""
    # Write the message to a temp file to avoid command line length limits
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
            # Convert /mnt/c/... to C:/...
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
            timeout=120  # Increase timeout for LLM responses
        )
        
        # Clean up temp file
        if temp_file.exists():
            temp_file.unlink()
        
        if result.returncode != 0:
            print(f"Error calling API: {result.stderr}")
            return None
        
        # Now we get just the response content
        output = result.stdout.strip()
        return output if output else None
        
    except subprocess.TimeoutExpired:
        print("API call timed out")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None


def read_go_file(file_path):
    """Read a Go file and return its content."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return None


def generate_test_for_file(go_file_path, output_dir):
    """Generate characterization tests for a single Go file using LLM."""
    print(f"\n{'='*80}")
    print(f"Generating tests for: {go_file_path.name}")
    print(f"{'='*80}\n")
    
    # Read the source file
    source_code = read_go_file(go_file_path)
    if not source_code:
        return False
    
    # Prepare the prompt for the LLM
    prompt = f"""You are a Go testing expert. Generate comprehensive characterization tests for the following Go file.

IMPORTANT REQUIREMENTS:
1. Generate ONLY the test file code - no explanations, no markdown formatting
2. Include package declaration (package config)
3. Import all necessary packages (testing, os, path/filepath, etc.)
4. Create table-driven tests where appropriate
5. Test both happy paths and error cases
6. Use t.TempDir() for file operations
7. For functions that require external dependencies (GitHub API, git commands, stdin/stdout):
   - Create basic tests for what CAN be tested (input validation, parsing)
   - Use t.Skip() with clear documentation for tests requiring mocking
   - Include detailed comments explaining what mocking would be needed
8. Make tests runnable immediately where possible

SOURCE FILE TO TEST:
```go
{source_code}
```

Generate the complete test file now:"""

    print("Calling LLM to generate tests...")
    
    # Call the API
    test_code = call_copilot_api(prompt)
    
    if not test_code:
        print("Failed to get response from API")
        return False
    
    # Clean up the response (remove markdown code fences if present)
    test_code = test_code.strip()
    if test_code.startswith("```go"):
        test_code = test_code[5:]  # Remove ```go
    if test_code.startswith("```"):
        test_code = test_code[3:]  # Remove ```
    if test_code.endswith("```"):
        test_code = test_code[:-3]  # Remove trailing ```
    test_code = test_code.strip()
    
    # Determine output file name
    base_name = go_file_path.stem
    test_file_name = f"{base_name}_test.go"
    output_path = output_dir / test_file_name
    
    # Write the test file
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(test_code)
        print(f"\n✅ Test file generated: {output_path}")
        
        # Show a preview
        lines = test_code.split('\n')
        print(f"\nPreview (first 20 lines):")
        print("-" * 80)
        for line in lines[:20]:
            print(line)
        if len(lines) > 20:
            print(f"... ({len(lines) - 20} more lines)")
        print("-" * 80)
        
        return True
        
    except Exception as e:
        print(f"Error writing test file: {e}")
        return False


def main():
    """Main entry point."""
    # Setup paths - find source directory from step3 structure
    script_dir = Path(__file__).parent
    structure_file = script_dir / "refactoring_output" / "step3_code_structure.json"
    
    with open(structure_file, 'r') as f:
        structure = json.load(f)
    
    source_file = Path(structure['file'])
    source_dir = source_file.parent  # Generate tests in the actual source directory
    
    if not source_dir.exists():
        print(f"Error: {source_dir} does not exist")
        sys.exit(1)
    
    # Find all Go files (excluding test files)
    go_files = sorted([
        f for f in source_dir.glob("*.go")
        if not f.name.endswith("_test.go")
    ])
    
    if not go_files:
        print(f"No Go files found in {source_dir}")
        sys.exit(1)
    
    print(f"\n{'='*80}")
    print(f"LLM Test Generator - Using Copilot API (localhost:3000)")
    print(f"Model: claude-sonnet-4.5 (Auto)")
    print(f"{'='*80}\n")
    print(f"Source directory: {source_dir}")
    
    print(f"\nFound {len(go_files)} Go files to test:")
    for f in go_files:
        print(f"  - {f.name}")
    
    # Process each file one at a time automatically
    results = {}
    
    for go_file in go_files:
        success = generate_test_for_file(go_file, source_dir)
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
    print(f"\nGenerated {success_count}/{len(results)} test files")


if __name__ == "__main__":
    main()
