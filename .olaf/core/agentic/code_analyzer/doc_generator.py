#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Documentation Generator - Step 11

Generates comprehensive documentation after refactoring:

Phase 1: Add inline comments to refactored code
Phase 2: Generate technical documentation (Docs/Technical/)
Phase 3: Generate functional documentation (Docs/Functional/)

Uses LLM to understand code and generate appropriate documentation
for different audiences.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def call_copilot_api(prompt, model="claude-sonnet-4.5", verbose=True):
    """Call the localhost:3000 Copilot API using PowerShell."""
    if verbose:
        print(f"\n[LLM] Calling {model} API...")
        print(f"[LLM] Prompt length: {len(prompt)} characters")
    
    # Create request payload
    request = {
        "message": prompt,
        "vendor": "copilot",
        "family": model
    }
    
    # Write to temp file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
        json.dump(request, f)
        temp_file = f.name
    
    try:
        # Convert WSL path to Windows path for PowerShell
        windows_path = temp_file.replace('/mnt/c/', 'C:/').replace('/', '\\')
        
        # Call PowerShell to invoke the API
        ps_command = f"""
        $body = Get-Content -Path '{windows_path}' -Raw
        $response = Invoke-RestMethod -Uri 'http://localhost:3000/chat' -Method Post -Body $body -ContentType 'application/json'
        Write-Output $response.response
        """
        
        result = subprocess.run(
            ['powershell.exe', '-Command', ps_command],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode != 0:
            print(f"[LLM] ❌ API call failed: {result.stderr}")
            return None
        
        # Extract response (skip PowerShell noise)
        response_text = result.stdout.strip()
        
        if verbose:
            print(f"[LLM] ✅ Response received: {len(response_text)} characters")
        
        return response_text
        
    finally:
        os.unlink(temp_file)


def add_inline_comments(source_dir, language):
    """
    Phase 1: Add inline comments to refactored code files.
    
    Reads each refactored file and uses LLM to add helpful inline comments
    explaining complex logic, algorithms, and important decisions.
    """
    print("\n" + "="*80)
    print("PHASE 1: ADDING INLINE COMMENTS TO REFACTORED CODE")
    print("="*80 + "\n")
    
    source_path = Path(source_dir)
    
    # Find all code files (based on language)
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
        'cpp': '*.cpp',
        'c': '*.c'
    }
    
    pattern = file_patterns.get(language.lower(), '*.go')
    code_files = list(source_path.glob(pattern))
    
    # Exclude test files for now
    code_files = [f for f in code_files if not f.stem.endswith('_test') and not f.stem.endswith('.test')]
    
    if not code_files:
        print(f"⚠️  No {pattern} files found in {source_dir}")
        return
    
    print(f"Found {len(code_files)} code files to document:\n")
    
    for code_file in code_files:
        print(f"📝 Processing: {code_file.name}")
        
        # Read current code
        with open(code_file, 'r', encoding='utf-8') as f:
            original_code = f.read()
        
        # Build prompt for LLM
        prompt = f"""You are a code documentation expert. Add helpful inline comments to this {language} code.

GUIDELINES:
- Add comments explaining WHY, not WHAT (code shows what)
- Document complex algorithms and non-obvious logic
- Explain important design decisions
- Add comments for edge cases and error handling
- Keep comments concise and professional
- Use the language's standard comment style
- DO NOT change the code logic, only add comments
- DO NOT remove existing comments

CODE TO DOCUMENT:
```{language}
{original_code}
```

Return ONLY the code with added inline comments. No explanations, no markdown blocks, just the code."""

        # Call LLM
        print(f"  [LLM] Requesting inline comments for {code_file.name}...")
        documented_code = call_copilot_api(prompt, verbose=True)
        
        if not documented_code:
            print(f"  ❌ Failed to document {code_file.name}")
            continue
        
        print(f"  [LLM] ✅ Completed inline comments for {code_file.name}")
        
        # Clean up response (remove markdown if LLM added it)
        documented_code = documented_code.strip()
        if documented_code.startswith('```'):
            lines = documented_code.split('\n')
            # Remove first line (```language) and last line (```)
            documented_code = '\n'.join(lines[1:-1])
        
        # Write back to file
        with open(code_file, 'w', encoding='utf-8') as f:
            f.write(documented_code)
        
        print(f"  ✅ Added inline comments to {code_file.name}")
    
    print(f"\n✅ Phase 1 complete - Inline comments added to {len(code_files)} files")


def generate_technical_documentation(structure_file, source_dir, output_dir):
    """
    Phase 2: Generate technical documentation for maintainers.
    
    Creates detailed technical docs explaining:
    - Architecture and module structure
    - API references for each module
    - Code flow and dependencies
    - Build and test instructions
    - Troubleshooting guide
    """
    print("\n" + "="*80)
    print("PHASE 2: GENERATING TECHNICAL DOCUMENTATION")
    print("="*80 + "\n")
    
    tech_doc_dir = Path(output_dir) / "Docs" / "Technical"
    tech_doc_dir.mkdir(parents=True, exist_ok=True)
    
    # Load structure
    with open(structure_file, 'r', encoding='utf-8') as f:
        structure = json.load(f)
    
    language = structure.get('language', 'unknown')
    source_path = Path(source_dir)
    
    # Collect all refactored code files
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
        'cpp': '*.cpp',
        'c': '*.c'
    }
    
    pattern = file_patterns.get(language.lower(), '*.go')
    code_files = list(source_path.glob(pattern))
    
    # Read all code
    code_contents = {}
    for code_file in code_files:
        with open(code_file, 'r', encoding='utf-8') as f:
            code_contents[code_file.name] = f.read()
    
    # Generate Architecture Overview
    print("📄 Generating: Architecture_Overview.md")
    
    arch_prompt = f"""You are a technical writer creating documentation for software engineers.

Generate a comprehensive Architecture Overview document for this refactored codebase.

LANGUAGE: {language}
ORIGINAL FILE: {structure.get('file', 'unknown')}

REFACTORED FILES:
{chr(10).join(f'- {name}' for name in sorted(code_contents.keys()))}

CODE STRUCTURE:
{json.dumps(structure, indent=2)}

Create a markdown document with:
1. **Overview** - High-level architecture description
2. **Module Breakdown** - What each file does and why it exists
3. **Dependencies** - How modules depend on each other
4. **Key Design Decisions** - Why code was split this way
5. **Data Flow** - How data flows through the system

Write for experienced developers who need to maintain this code."""

    print("  [LLM] Requesting Architecture_Overview...")
    arch_doc = call_copilot_api(arch_prompt, verbose=True)
    if arch_doc:
        with open(tech_doc_dir / "Architecture_Overview.md", 'w', encoding='utf-8') as f:
            f.write(arch_doc)
        print("  [LLM] ✅ Architecture_Overview.md created")
    
    # Generate API Reference for each module
    print("📄 Generating: API_Reference.md")
    
    api_prompt = f"""You are a technical writer creating API documentation.

Generate a comprehensive API Reference for this {language} codebase.

MODULES AND CODE:
"""
    
    for filename, code in sorted(code_contents.items()):
        api_prompt += f"\n{'='*80}\nFILE: {filename}\n{'='*80}\n{code}\n\n"
    
    api_prompt += """
Create a markdown document with:
1. **Public API** - All exported/public functions and their signatures
2. **Function Documentation** - Parameters, return values, errors/exceptions
3. **Usage Examples** - Code examples for each major function
4. **Type Definitions** - Important types/classes/structs

Format for developers who need to call these functions."""

    print("  [LLM] Requesting API_Reference...")
    api_doc = call_copilot_api(api_prompt, verbose=True)
    if api_doc:
        with open(tech_doc_dir / "API_Reference.md", 'w', encoding='utf-8') as f:
            f.write(api_doc)
        print("  [LLM] ✅ API_Reference.md created")
    
    # Generate Maintenance Guide
    print("📄 Generating: Maintenance_Guide.md")
    
    maint_prompt = f"""You are a technical writer creating maintenance documentation.

Generate a Maintenance Guide for this {language} codebase.

STRUCTURE:
{json.dumps(structure, indent=2)}

Create a markdown document with:
1. **Building the Code** - How to build and compile
2. **Running Tests** - How to run the test suite
3. **Common Modifications** - How to add new features or modify existing ones
4. **Troubleshooting** - Common issues and solutions
5. **Code Standards** - Coding conventions used in this codebase

Write for engineers who will extend and maintain this code."""

    print("  [LLM] Requesting Maintenance_Guide...")
    maint_doc = call_copilot_api(maint_prompt, verbose=True)
    if maint_doc:
        with open(tech_doc_dir / "Maintenance_Guide.md", 'w', encoding='utf-8') as f:
            f.write(maint_doc)
        print("  [LLM] ✅ Maintenance_Guide.md created")
    
    print(f"\n✅ Phase 2 complete - Technical docs created in: {tech_doc_dir}")


def generate_functional_documentation(structure_file, source_dir, output_dir):
    """
    Phase 3: Generate functional documentation for non-technical stakeholders.
    
    Creates business-focused docs explaining:
    - What the system does (business perspective)
    - Key features and capabilities
    - User workflows
    - Configuration options
    - Non-technical troubleshooting
    """
    print("\n" + "="*80)
    print("PHASE 3: GENERATING FUNCTIONAL DOCUMENTATION")
    print("="*80 + "\n")
    
    func_doc_dir = Path(output_dir) / "Docs" / "Functional"
    func_doc_dir.mkdir(parents=True, exist_ok=True)
    
    # Load structure
    with open(structure_file, 'r', encoding='utf-8') as f:
        structure = json.load(f)
    
    language = structure.get('language', 'unknown')
    source_path = Path(source_dir)
    
    # Collect code for context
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
        'cpp': '*.cpp',
        'c': '*.c'
    }
    
    pattern = file_patterns.get(language.lower(), '*.go')
    code_files = list(source_path.glob(pattern))
    
    # Read all code for context
    all_code = ""
    for code_file in code_files:
        with open(code_file, 'r', encoding='utf-8') as f:
            all_code += f"\n{'='*80}\n{code_file.name}\n{'='*80}\n{f.read()}\n"
    
    # Generate Feature Overview
    print("📄 Generating: Feature_Overview.md")
    
    feature_prompt = f"""You are a technical writer creating documentation for business users and product managers.

Analyze this {language} codebase and create a Feature Overview.

CODE CONTEXT:
{all_code[:8000]}  

Create a NON-TECHNICAL markdown document with:
1. **What This System Does** - Business purpose in plain language
2. **Key Capabilities** - What features are available
3. **User Workflows** - How users interact with the system
4. **Benefits** - Why this system is valuable

NO CODE. NO TECHNICAL JARGON. Write for product managers and business stakeholders."""

    print("  [LLM] Requesting Feature_Overview...")
    feature_doc = call_copilot_api(feature_prompt, verbose=True)
    if feature_doc:
        with open(func_doc_dir / "Feature_Overview.md", 'w', encoding='utf-8') as f:
            f.write(feature_doc)
        print("  [LLM] ✅ Feature_Overview.md created")
    
    # Generate User Guide
    print("📄 Generating: User_Guide.md")
    
    user_prompt = f"""You are a technical writer creating documentation for end users.

Analyze this {language} codebase and create a User Guide.

CODE CONTEXT:
{all_code[:8000]}

Create a NON-TECHNICAL markdown document with:
1. **Getting Started** - How to begin using the system
2. **Common Tasks** - Step-by-step instructions for typical use cases
3. **Configuration** - How to configure settings (non-technical explanation)
4. **Troubleshooting** - Common problems and solutions (non-technical)
5. **FAQ** - Frequently asked questions

Avoid code and technical details. Write for non-technical users."""

    print("  [LLM] Requesting User_Guide...")
    user_doc = call_copilot_api(user_prompt, verbose=True)
    if user_doc:
        with open(func_doc_dir / "User_Guide.md", 'w', encoding='utf-8') as f:
            f.write(user_doc)
        print("  [LLM] ✅ User_Guide.md created")
    
    # Generate Refactoring Summary
    print("📄 Generating: Refactoring_Summary.md")
    
    summary_prompt = f"""You are a technical writer explaining code refactoring to business stakeholders.

This codebase was recently refactored. Explain what was done and why it matters.

ORIGINAL FILE: {structure.get('file', 'unknown')}
LANGUAGE: {language}

REFACTORED INTO:
{chr(10).join(f'- {f.name}' for f in code_files)}

Create a NON-TECHNICAL markdown document with:
1. **What Was Changed** - High-level summary of the refactoring
2. **Why It Matters** - Business benefits (maintainability, reliability, speed)
3. **Impact on Users** - How this affects end users (should be minimal)
4. **Next Steps** - What comes after this refactoring

Write for executives and product owners who need to understand the business value."""

    print("  [LLM] Requesting Refactoring_Summary...")
    summary_doc = call_copilot_api(summary_prompt, verbose=True)
    if summary_doc:
        with open(func_doc_dir / "Refactoring_Summary.md", 'w', encoding='utf-8') as f:
            f.write(summary_doc)
        print("  [LLM] ✅ Refactoring_Summary.md created")
    
    print(f"\n✅ Phase 3 complete - Functional docs created in: {func_doc_dir}")


def main():
    """Main entry point."""
    script_dir = Path(__file__).parent
    structure_file = script_dir / "refactoring_output" / "step3_code_structure.json"
    
    if not structure_file.exists():
        print(f"Error: {structure_file} does not exist")
        sys.exit(1)
    
    with open(structure_file, 'r') as f:
        structure = json.load(f)
    
    language = structure.get('language', 'unknown')
    source_file = Path(structure['file'])
    source_dir = source_file.parent
    
    print(f"\n{'='*80}")
    print(f"STEP 11: DOCUMENTATION GENERATION")
    print(f"{'='*80}")
    print(f"Language: {language}")
    print(f"Source Directory: {source_dir}")
    print(f"{'='*80}\n")
    
    # Phase 1: Add inline comments
    add_inline_comments(source_dir, language)
    
    # Phase 2: Generate technical documentation
    generate_technical_documentation(structure_file, source_dir, source_dir)
    
    # Phase 3: Generate functional documentation
    generate_functional_documentation(structure_file, source_dir, source_dir)
    
    print(f"\n{'='*80}")
    print("✅ STEP 11 COMPLETE - ALL DOCUMENTATION GENERATED")
    print(f"{'='*80}")
    print(f"\n📁 Documentation Structure:")
    print(f"  {source_dir}/Docs/")
    print(f"    └── Technical/")
    print(f"        ├── Architecture_Overview.md")
    print(f"        ├── API_Reference.md")
    print(f"        └── Maintenance_Guide.md")
    print(f"    └── Functional/")
    print(f"        ├── Feature_Overview.md")
    print(f"        ├── User_Guide.md")
    print(f"        └── Refactoring_Summary.md")
    print(f"\n📝 Inline comments added to all source files")
    print()


if __name__ == "__main__":
    main()
