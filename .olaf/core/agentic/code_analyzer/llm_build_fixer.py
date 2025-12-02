#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LLM-based Build Fixer for Step 7
Iteratively builds the refactored code and uses LLM (localhost:3000) 
to fix errors until the build succeeds.

Language-agnostic version using build_runner.py
"""

import json
import subprocess
import sys
from pathlib import Path
from build_runner import BuildRunner


def call_copilot_api(message, vendor="copilot", family="claude-sonnet-4.5"):
    """Call the localhost:3000 Copilot API using PowerShell."""
    # Create temp file in Windows-accessible location
    import tempfile
    import os
    import platform
    
    # Use Windows-native temp path on Windows, WSL path on Unix
    if platform.system() == "Windows":
        temp_dir = Path("C:/tmp")
    else:
        temp_dir = Path("/mnt/c/tmp")
    
    temp_dir.mkdir(exist_ok=True)
    temp_file = temp_dir / f"temp_prompt_{os.getpid()}.json"
    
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
        if wsl_path.startswith('/mnt/c/'):
            win_path = 'C:' + wsl_path[6:]  # /mnt/c/tmp/file -> C:/tmp/file
        elif wsl_path.startswith('/mnt/'):
            parts = wsl_path.split('/')
            drive = parts[2].upper()
            rest = '/'.join(parts[3:])
            win_path = f"{drive}:/{rest}"
        else:
            win_path = wsl_path
        
        ps_command = f"""
        $body = Get-Content -Path '{win_path}' -Raw
        $response = Invoke-RestMethod -Uri 'http://localhost:3000/chat' -Method Post -ContentType 'application/json; charset=utf-8' -Body $body
        [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
        $response.response
        """.strip()
        
        result = subprocess.run(
            ["powershell.exe", "-Command", ps_command],
            capture_output=True,
            text=False,
            timeout=300  # 5 minutes for complex refactoring
        )
        
        if temp_file.exists():
            temp_file.unlink()
        
        if result.returncode != 0:
            stderr = result.stderr.decode('utf-8', errors='replace')
            print(f"\n❌ PowerShell Error:")
            print(f"Return code: {result.returncode}")
            print(f"Error: {stderr}")
            return None
        
        # Decode with error handling
        try:
            output = result.stdout.decode('utf-8', errors='replace').strip()
        except Exception as e:
            print(f"Decoding error: {e}")
            try:
                output = result.stdout.decode('latin-1').strip()
            except:
                output = result.stdout.decode('utf-8', errors='ignore').strip()
        
        return output if output else None
        
    except subprocess.TimeoutExpired:
        print("\n❌ API call timed out after 5 minutes")
        print("The LLM might be processing a complex request")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        if temp_file.exists():
            temp_file.unlink()


def run_build(build_dir, language):
    """Try to build the code and capture errors using universal build runner."""
    runner = BuildRunner(language, build_dir)
    return runner.run_build()


def read_file_content(file_path):
    """Read a file and return its content."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {e}"


def apply_fixes(extracted_dir, fixes):
    """Apply the fixes suggested by LLM."""
    print("\n" + "="*80)
    print("Applying fixes...")
    print("="*80 + "\n")
    
    applied = 0
    failed = 0
    
    for fix in fixes:
        file_path = extracted_dir / fix['file']
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(fix['content'])
            print(f"✅ Fixed: {fix['file']}")
            applied += 1
        except Exception as e:
            print(f"❌ Failed to fix {fix['file']}: {e}")
            failed += 1
    
    return applied, failed


def parse_llm_fixes(llm_response, extracted_dir):
    """Parse the LLM response to extract file fixes."""
    # The LLM should return fixes in a structured format
    # Try to parse markdown code blocks with file names
    
    fixes = []
    lines = llm_response.split('\n')
    current_file = None
    current_content = []
    in_code_block = False
    
    for i, line in enumerate(lines):
        # Look for file names in headers or comments
        # Patterns: ### File: seed.go  or  **File: seed.go** or **`seed.go`**
        if ('###' in line or '**File:' in line or '**`' in line or 'File:' in line) and '.go' in line:
            # Extract filename
            for word in line.replace('`', ' ').replace('*', ' ').replace(':', ' ').split():
                if '.go' in word:
                    # Save previous file if exists
                    if current_file and current_content:
                        fixes.append({
                            'file': current_file,
                            'content': '\n'.join(current_content)
                        })
                    
                    current_file = word.strip('`*:,')
                    current_content = []
                    in_code_block = False
                    print(f"  Found file to fix: {current_file}")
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
    
    print(f"\n  Parsed {len(fixes)} file fix(es) from LLM response")
    return fixes


def fix_build_errors(extracted_dir, language, max_iterations=5):
    """Iteratively fix build errors using LLM."""
    
    iteration = 0
    
    while iteration < max_iterations:
        iteration += 1
        
        print(f"\n{'#'*80}")
        print(f"# Iteration {iteration}/{max_iterations}")
        print(f"{'#'*80}")
        
        # Try to build
        build_result = run_build(extracted_dir, language)
        
        if build_result["success"]:
            print(f"\n{'='*80}")
            print("🎉 BUILD SUCCESSFUL!")
            print(f"{'='*80}")
            print(f"Fixed in {iteration} iteration(s)")
            return True
        
        # Build failed - get LLM to fix it
        print(f"\n❌ Build failed with {len(build_result['errors'])} error(s)")
        
        # Show errors
        print("\nErrors:")
        print("-" * 80)
        for error in build_result['errors'][:3]:  # Show first 3 errors
            print(error[:500])  # Limit error length
            print("-" * 40)
        
        # Read affected files (language-agnostic file patterns)
        file_patterns = {
            'go': '*.go',
            'python': '*.py',
            'java': '*.java',
            'javascript': '*.js',
            'typescript': '*.ts',
            'rust': '*.rs',
            'csharp': '*.cs',
            'ruby': '*.rb',
            'php': '*.php',
            'c': '*.c',
            'cpp': '*.cpp'
        }
        
        pattern = file_patterns.get(language.lower(), '*.*')
        source_files = list(extracted_dir.glob(pattern))
        
        files_content = {}
        for source_file in source_files:
            files_content[source_file.name] = read_file_content(source_file)
        
        # Prepare prompt for LLM
        files_json = json.dumps(files_content, indent=2)
        errors_text = '\n\n'.join(build_result['errors'])
        
        prompt = f"""You are fixing build errors after refactoring {language.upper()} code. The code has been split into multiple files and has syntax/import/compilation errors.

BUILD ERRORS:
```
{errors_text}
```

CURRENT FILES:
{files_json}

Analyze the errors and provide fixes. For each file that needs changes, output:

### File: filename.{pattern.replace('*.', '')}
```{language}
<complete fixed file content>
```

Focus on:
1. Missing imports/includes (add required ones)
2. Unused imports/includes (remove them)
3. Syntax errors (fix them)
4. Package/namespace names (ensure consistency)
5. Type errors (fix type mismatches)
6. Missing dependencies

Provide COMPLETE file contents for each file that needs changes, not just snippets.
"""

        print("\n" + "="*80)
        print("🤖 Asking LLM for fixes...")
        print("="*80)
        
        llm_response = call_copilot_api(prompt)
        
        if not llm_response:
            print("\n❌ Failed to get LLM response")
            print("Check:")
            print("  1. Is localhost:3000 API running?")
            print("  2. Was there a timeout or PowerShell error above?")
            print("  3. Is the prompt too large?")
            return False
        
        print("\n✅ LLM response received, parsing fixes...")
        
        # Parse and apply fixes
        fixes = parse_llm_fixes(llm_response, extracted_dir)
        
        if not fixes:
            print("⚠️  LLM didn't provide structured fixes, showing response:")
            print(llm_response[:1000])
            return False
        
        applied, failed = apply_fixes(extracted_dir, fixes)
        
        print(f"\nApplied {applied} fix(es), {failed} failed")
        
        if applied == 0:
            print("⚠️  No fixes were applied, stopping")
            return False
    
    print(f"\n{'='*80}")
    print(f"❌ Failed to fix build after {max_iterations} iterations")
    print(f"{'='*80}")
    return False


def implement_class_refactoring(build_dir, language, refactoring_plan, structure):
    """
    Implement class-based refactoring using LLM.
    
    For OOP languages (TypeScript, Java, etc.), this reads the refactoring plan
    from Step 5 and asks the LLM to implement it (split classes, extract methods, etc.)
    """
    source_file = Path(structure['file'])
    
    # Read the current source file
    with open(source_file, 'r', encoding='utf-8') as f:
        current_source = f.read()
    
    # Build prompt for LLM
    prompt = f"""You are implementing a class refactoring plan for a {language.upper()} file.

**REFACTORING PLAN** (from Step 5 analysis):
{refactoring_plan}

**CURRENT SOURCE FILE**: {source_file.name}
```{language}
{current_source}
```

**YOUR TASK**:
1. Read the refactoring plan carefully
2. Implement the recommended changes to the source code
3. Provide the COMPLETE refactored file content

**REQUIREMENTS**:
- Maintain all existing functionality
- Follow the plan's recommendations (split classes, extract methods, etc.)
- Ensure code compiles and follows {language} best practices
- If the plan recommends creating NEW files, provide them separately
- Use proper {language} syntax and idioms

**OUTPUT FORMAT**:
For each file to create or modify, use this format:

FILE: <filename>
```{language}
<complete file content>
```

If you're not making changes (plan says no refactoring needed), just respond: "NO_CHANGES_REQUIRED"
"""

    response = call_copilot_api(prompt)
    
    if not response:
        print("❌ LLM did not respond")
        return False
    
    if "NO_CHANGES_REQUIRED" in response:
        print("✅ LLM confirmed: no changes required")
        return True
    
    # Parse the response to extract files
    print("\n" + "="*80)
    print("LLM Response - Refactored Files:")
    print("="*80)
    
    files_created = 0
    files_modified = 0
    
    # Simple parser for FILE: <name> sections
    lines = response.split('\n')
    current_file = None
    current_content = []
    in_code_block = False
    
    for line in lines:
        if line.startswith('FILE:'):
            # Save previous file if exists
            if current_file and current_content:
                # Handle file path - remove src/services prefix if LLM included full path
                file_name = current_file
                if file_name.startswith('src/services/'):
                    file_name = file_name.replace('src/services/', '', 1)
                
                # Create parent directories if needed
                file_path = build_dir / file_name
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
                content = '\n'.join(current_content)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                if file_path.exists() and source_file.exists() and file_path.samefile(source_file):
                    files_modified += 1
                    print(f"✏️  Modified: {current_file}")
                else:
                    files_created += 1
                    print(f"✨ Created: {current_file}")
            
            # Start new file
            current_file = line.split('FILE:')[1].strip()
            current_content = []
            in_code_block = False
            
        elif current_file:
            # Check for code block markers
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                continue
            
            if in_code_block:
                current_content.append(line)
    
    # Save last file
    if current_file and current_content:
        # Handle file path - remove src/services prefix if LLM included full path
        file_name = current_file
        if file_name.startswith('src/services/'):
            file_name = file_name.replace('src/services/', '', 1)
        
        # Create parent directories if needed
        file_path = build_dir / file_name
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        content = '\n'.join(current_content)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        if file_path.exists() and source_file.exists() and file_path.samefile(source_file):
            files_modified += 1
            print(f"✏️  Modified: {current_file}")
        else:
            files_created += 1
            print(f"✨ Created: {current_file}")
    
    print("="*80)
    print(f"\n📊 Summary: {files_modified} modified, {files_created} created")
    
    if files_created + files_modified > 0:
        print("✅ Class refactoring implemented")
        return True
    else:
        print("⚠️  No files were created or modified")
        return False


def main():
    """Main entry point."""
    script_dir = Path(__file__).parent
    
    # Load structure to find source directory and language
    structure_file = script_dir / "refactoring_output" / "step3_code_structure.json"
    with open(structure_file, 'r') as f:
        structure = json.load(f)
    
    source_file = Path(structure['file'])
    build_dir = source_file.parent  # Build in the actual source directory
    language = structure.get('language', 'unknown')
    
    print(f"\n{'='*80}")
    print(f"LLM Build Fixer - Step 7")
    print(f"Using Copilot API (localhost:3000)")
    print(f"Model: claude-sonnet-4.5")
    print(f"Language: {language}")
    print(f"{'='*80}\n")
    print(f"Build directory: {build_dir}")
    
    # Check if this is a class-based language that skipped Step 6
    is_class_based = language.lower() in ['typescript', 'javascript', 'java', 'csharp', 'c#', 'kotlin', 'swift']
    refactoring_plan_file = script_dir / "refactoring_output" / "step5_refactoring_plan.md"
    
    if is_class_based and refactoring_plan_file.exists():
        print(f"\n{'='*80}")
        print(f"CLASS-BASED REFACTORING IMPLEMENTATION")
        print(f"{'='*80}")
        print(f"Language: {language} (class-based)")
        print(f"Step 6 was skipped (mechanical extraction not applicable)")
        print(f"Now implementing refactoring plan from Step 5...")
        print(f"{'='*80}\n")
        
        # Read the refactoring plan
        with open(refactoring_plan_file, 'r', encoding='utf-8') as f:
            refactoring_plan = f.read()
        
        # Check if plan says no refactoring needed
        if "NO_REFACTORING_NEEDED" in refactoring_plan or "No refactoring recommended" in refactoring_plan:
            print("⏭️  Refactoring plan indicates no changes needed")
            print("   Skipping to build validation")
        else:
            # Implement the class refactoring using LLM
            print("📋 Reading refactoring plan...")
            print("🤖 Asking LLM to implement the refactoring...\n")
            
            success = implement_class_refactoring(build_dir, language, refactoring_plan, structure)
            
            if not success:
                print("\n⚠️  Class refactoring implementation had issues")
                print("   Proceeding to build fixing phase...\n")
    
    if not build_dir.exists():
        print(f"Error: {build_dir} does not exist")
        sys.exit(1)
    
    # Check if there are source files
    file_patterns = {
        'go': '*.go',
        'python': '*.py',
        'java': '*.java',
        'javascript': '*.js',
        'typescript': '*.ts',
        'rust': '*.rs',
        'csharp': '*.cs',
        'ruby': '*.rb',
        'php': '*.php'
    }
    
    pattern = file_patterns.get(language.lower(), '*.*')
    source_files = list(build_dir.glob(pattern))
    
    if not source_files:
        print(f"No {language} files found in {build_dir}")
        sys.exit(1)
    
    print(f"Found {len(source_files)} {language} file(s):")
    for f in source_files:
        print(f"  - {f.name}")
    
    # Start the iterative fix process
    success = fix_build_errors(build_dir, language)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
