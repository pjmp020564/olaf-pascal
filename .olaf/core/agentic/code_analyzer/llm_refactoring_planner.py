#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LLM-based Refactoring Planner for Step 4
Uses the Copilot API (localhost:3000) to generate a refactoring plan
from the code structure extracted in Step 3.
"""

import json
import subprocess
import sys
from pathlib import Path

# Ensure UTF-8 output on Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')


def call_copilot_api(message, vendor="copilot", family="claude-sonnet-4.5", verbose=True):
    """Call the localhost:3000 Copilot API using PowerShell."""
    if verbose:
        print(f"\n[LLM] Calling {family} API...")
        print(f"[LLM] Prompt length: {len(message)} characters")
    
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
            text=False,  # Get bytes instead of text
            timeout=120  # Increase timeout for LLM responses
        )
        
        # Clean up temp file
        if temp_file.exists():
            temp_file.unlink()
        
        if result.returncode != 0:
            error_msg = result.stderr.decode('utf-8', errors='replace')
            if verbose:
                print(f"[LLM] ❌ API call failed: {error_msg}")
            return None
        
        # Decode with error handling
        try:
            output = result.stdout.decode('utf-8', errors='replace').strip()
        except Exception as e:
            if verbose:
                print(f"[LLM] Decoding error: {e}")
            # Try other encodings
            try:
                output = result.stdout.decode('latin-1').strip()
            except:
                output = result.stdout.decode('utf-8', errors='ignore').strip()
        
        if verbose and output:
            print(f"[LLM] ✅ Response received: {len(output)} characters")
        
        return output if output else None
        
    except subprocess.TimeoutExpired:
        print("API call timed out")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        # Ensure cleanup
        if temp_file.exists():
            temp_file.unlink()


def read_code_structure(structure_file):
    """Read the Step 3 code structure JSON file."""
    try:
        with open(structure_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error reading {structure_file}: {e}")
        return None


def generate_refactoring_plan(structure_data, output_file):
    """Generate a refactoring plan using LLM based on code structure."""
    
    print(f"\n{'='*80}")
    print(f"Generating Refactoring Plan")
    print(f"{'='*80}\n")
    
    # Get language from structure data
    language = structure_data.get('language', 'unknown').lower()
    source_file = structure_data.get('file', 'unknown')
    total_functions = structure_data.get('total_functions', 0)
    
    # Prepare the prompt for the LLM
    structure_json = json.dumps(structure_data, indent=2)
    
    prompt = f"""You are an expert software architect specializing in code refactoring. Analyze the following code structure data and generate a comprehensive refactoring plan.

IMPORTANT: Only propose mechanical function extraction if it makes sense for this language and code structure.

Language: {language}
Source file: {source_file}
Total functions: {total_functions}

LANGUAGE-SPECIFIC GUIDELINES:
- **Go/Python**: Standalone functions can be mechanically extracted to separate files
- **TypeScript/JavaScript/Java/C#**: Use class-based architecture. Mechanical function extraction typically doesn't apply.
  For these languages, refactoring should focus on:
  * Extracting classes to separate files
  * Splitting large classes into smaller, focused classes
  * Moving methods between classes
  * Creating interfaces/abstractions
  
If the code structure doesn't benefit from mechanical extraction (e.g., it's already well-organized, 
or it's a class-based language with methods that should stay together), respond with:

```
NO_REFACTORING_NEEDED

Reason: [Explain why mechanical extraction is not beneficial]
Recommendations: [Optional suggestions for other types of refactoring that could be done manually or via LLM]
```

CODE STRUCTURE DATA:
```json
{structure_json}
```

If refactoring IS beneficial, generate a detailed plan with the following sections:

1. **Current State Analysis**
   - Summarize the file: total lines, number of functions, complexity metrics
   - Identify the main concerns/responsibilities in the code

2. **Semantic Grouping**
   - Group functions by their semantic responsibility (NOT by name prefix)
   - Examples: File I/O, Validation, Git Operations, User Interaction, Orchestration
   - For each group, list the functions and explain why they belong together

3. **Proposed File Structure**
   - Suggest new file names for each group
   - Explain the naming rationale
   - Specify which functions should stay in the original file (orchestrators, public API)

4. **Extraction Order**
   - Determine safe extraction order based on dependencies
   - Use coupling levels (0 = no dependencies, can extract first)
   - Level 0: Functions with no dependencies on other functions
   - Level 1: Functions that depend on Level 0
   - Level 2: Functions that depend on Level 1, etc.

5. **Dependencies and Imports**
   - Identify shared dependencies between modules
   - Determine which imports each new file will need
   - Flag potential import cycles

6. **Risk Assessment**
   - Identify high-risk extractions (high complexity, many callers)
   - Suggest which functions to extract first (low risk)
   - Note any functions that might need interface changes

7. **Testing Strategy**
   - Recommend what should be tested after extraction
   - Identify critical paths that need characterization tests

Format the plan as clear, well-structured markdown. Be specific about which functions go where and why.
"""

    print("\n" + "="*80)
    print("Calling LLM to generate refactoring plan...")
    print(f"Source file: {source_file}")
    print(f"Language: {language}")
    print(f"Total functions: {total_functions}")
    print("="*80)
    
    # Call the API (verbose=True by default)
    plan_markdown = call_copilot_api(prompt, verbose=True)
    
    if not plan_markdown:
        print("\n❌ Failed to get response from API")
        return False
    
    print("\n✅ LLM response received, processing...")
    
    # Check if LLM says no refactoring is needed
    if "NO_REFACTORING_NEEDED" in plan_markdown:
        print("\n" + "="*80)
        print("⏭️  LLM Assessment: Mechanical extraction not beneficial")
        print("="*80)
        
        # Extract the reason and recommendations
        lines = plan_markdown.strip().split('\n')
        for line in lines:
            if line.strip():
                print(f"   {line}")
        
        # Write a simple marker file so step 6 knows to skip
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"# Refactoring Plan: {source_file}\n\n")
                f.write(plan_markdown.strip())
            
            print(f"\n✅ Assessment saved: {output_file}")
            print("   → Step 6 (mechanical extraction) will be skipped")
            print("   → Refactoring can be done via LLM in Step 7 if needed")
            return True
        except Exception as e:
            print(f"Error writing assessment: {e}")
            return False
    
    # Clean up the response (remove markdown code fences if present)
    plan_markdown = plan_markdown.strip()
    if plan_markdown.startswith("```markdown"):
        plan_markdown = plan_markdown[11:]
    if plan_markdown.startswith("```"):
        plan_markdown = plan_markdown[3:]
    if plan_markdown.endswith("```"):
        plan_markdown = plan_markdown[:-3]
    plan_markdown = plan_markdown.strip()
    
    # Write the plan to file
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"# Refactoring Plan: {structure_data.get('file', 'Unknown File')}\n\n")
            f.write(plan_markdown)
        
        print(f"\n✅ Refactoring plan generated: {output_file}")
        print(f"   Lines: {len(plan_markdown.split(chr(10)))}")
        
        # Show a preview
        lines = plan_markdown.split('\n')
        print(f"\nPreview (first 30 lines):")
        print("-" * 80)
        for line in lines[:30]:
            print(line)
        if len(lines) > 30:
            print(f"... ({len(lines) - 30} more lines)")
        print("-" * 80)
        
        return True
        
    except Exception as e:
        print(f"Error writing plan file: {e}")
        return False


def main():
    """Main entry point."""
    # Setup paths
    script_dir = Path(__file__).parent
    output_dir = script_dir / "refactoring_output"
    structure_file = output_dir / "step3_code_structure.json"
    plan_file = output_dir / "step4_refactoring_plan.md"
    
    print(f"\n{'='*80}")
    print(f"LLM Refactoring Planner - Step 4")
    print(f"Using Copilot API (localhost:3000)")
    print(f"Model: claude-sonnet-4.5")
    print(f"{'='*80}\n")
    
    # Check if Step 3 output exists
    if not structure_file.exists():
        print(f"Error: {structure_file} does not exist")
        print("Please run Step 3 (code structure extraction) first")
        sys.exit(1)
    
    # Read the code structure data
    print(f"Reading code structure from: {structure_file}")
    structure_data = read_code_structure(structure_file)
    
    if not structure_data:
        print("Failed to read code structure data")
        sys.exit(1)
    
    # Generate the refactoring plan
    success = generate_refactoring_plan(structure_data, plan_file)
    
    if success:
        print(f"\n{'='*80}")
        print("SUCCESS")
        print(f"{'='*80}")
        print(f"Refactoring plan saved to: {plan_file}")
        print(f"\nNext step: Review the plan, then run Step 5 (mechanical extraction)")
    else:
        print(f"\n{'='*80}")
        print("FAILED")
        print(f"{'='*80}")
        sys.exit(1)


if __name__ == "__main__":
    main()
