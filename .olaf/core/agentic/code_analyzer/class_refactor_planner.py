#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Class-based Refactoring Planner

For object-oriented languages (TypeScript, Java, C#, etc.), this provides
intelligent refactoring suggestions based on class structure and responsibilities.

Unlike function extraction (which works for Go/Python), this focuses on:
- Extracting classes to separate files
- Splitting large classes by responsibility
- Creating interfaces/abstractions
- Moving methods between classes
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, Any
import tempfile

# Ensure UTF-8 output on Windows consoles to avoid UnicodeEncodeError
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass


def call_copilot_api(message, vendor="copilot", family="claude-sonnet-4.5"):
    """Call the localhost:3000 Copilot API using PowerShell."""
    # Create temp file in a native temp directory (Windows-safe)
    import os
    temp_dir = Path(tempfile.gettempdir())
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
        
        # Use absolute path directly (native Windows path)
        win_path = str(temp_file.resolve())
        
        ps_command = f"""
        $body = Get-Content -Path '{win_path}' -Raw
        $response = Invoke-RestMethod -Uri 'http://localhost:3000/chat' -Method Post -ContentType 'application/json; charset=utf-8' -Body $body
        [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
        $response.response
        """.strip()
        
        result = subprocess.run(
            ["powershell.exe", "-Command", ps_command],
            capture_output=True,
            text=False,  # Get bytes to handle encoding properly
            timeout=120
        )
        
        if temp_file.exists():
            temp_file.unlink()
        
        if result.returncode != 0:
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
        
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        if temp_file.exists():
            temp_file.unlink()


def generate_class_refactoring_plan(structure_data: Dict[str, Any], output_file: str):
    """
    Generate a class-based refactoring plan using LLM from parsed structure data.
    
    Args:
        structure_data: Parsed class structure from TypeScriptClassAnalyzer
        output_file: Where to save the refactoring plan
    """
    
    language = structure_data.get('language', 'unknown')
    source_file = structure_data.get('file', 'unknown')
    
    print(f"\n{'='*80}")
    print(f"Class-Based Refactoring Analysis")
    print(f"{'='*80}")
    print(f"Source: {source_file}")
    print(f"Language: {language}")
    print(f"{'='*80}\n")
    
    total_lines = structure_data.get('total_lines', 0)
    total_classes = structure_data.get('total_classes', 0)
    classes = structure_data.get('classes', [])
    
    print("File metrics:")
    print(f"   Lines: {total_lines}")
    print(f"   Classes: {total_classes}")
    
    # Convert structure data to JSON for LLM
    structure_json = json.dumps(structure_data, indent=2)
    
    # Build the prompt with structured data instead of raw source
    prompt = f"""You are an expert software architect specializing in object-oriented refactoring.

Analyze this {language.upper()} file's class structure and provide a detailed refactoring plan to improve maintainability and adherence to SOLID principles.

**IMPORTANT**: You are receiving PARSED STRUCTURE DATA (not raw source code). This data was extracted using tree-sitter and contains:
- Complete class hierarchies
- All methods with their signatures, access modifiers, and complexity
- Properties/fields
- Import/export information
- Line counts and complexity metrics

SOURCE FILE: {Path(source_file).name}
LANGUAGE: {language}
SIZE: {total_lines} lines, {total_classes} classes

**PARSED CLASS STRUCTURE**:
```json
{structure_json}
```

Provide a comprehensive refactoring analysis with these sections:

## 1. Current Structure Analysis
- Summarize each class: purpose, number of methods, line count
- Identify responsibilities of each class
- Note class relationships (extends, implements)

## 2. Code Smells & Issues
Identify problems such as:
- **God Class**: Classes with too many responsibilities (>300 lines, >15 methods)
- **Long Method**: Methods exceeding 50 lines
- **Feature Envy**: Methods that might belong in other classes
- **High Complexity**: Methods with cyclomatic complexity >10
- **Poor Cohesion**: Classes mixing unrelated responsibilities

## 3. Recommended Refactorings

For each refactoring, specify:
- **Type**: (Extract Class, Split Class, Extract Interface, Move Method, etc.)
- **Target**: Which class/method to refactor
- **Reason**: Why this improves the code
- **New Structure**: Proposed new file/class names
- **Methods to Move**: Specific method names from the structure data
- **Risk Level**: Low/Medium/High

### Example format:
```
### Refactoring 1: Extract Helper Class
- **From**: `InstallationManager` (589 lines, 25 methods)
- **To**: New file `DownloadService.ts`
- **Methods to move**: downloadBundle, verifyChecksum, extractArchive
- **Reason**: Download operations are a separate concern from installation management
- **Risk**: Low - methods are self-contained with clear interfaces
- **New Dependencies**: InstallationManager will depend on DownloadService
```

## 4. Implementation Strategy

Provide step-by-step approach:
1. Which refactoring to do first (lowest risk)
2. Order of subsequent refactorings
3. Testing strategy after each change
4. How to maintain backward compatibility

## 5. New File Structure

Propose the final organization:
```
src/services/
  ├── InstallationManager.ts (reduced from {total_lines} to ~250 lines)
  ├── DownloadService.ts (new, ~150 lines)
  ├── ValidationService.ts (new, ~100 lines)
  └── ...
```

## 6. Dependency Injection Pattern

Show how classes will interact after refactoring:
```typescript
class InstallationManager {{
  constructor(
    private downloadService: DownloadService,
    private validationService: ValidationService
  ) {{}}
  
  async install() {{
    await this.downloadService.download(...);
    await this.validationService.validate(...);
  }}
}}
```

## 7. Risk Assessment
- High-risk refactorings and mitigation strategies
- Testing requirements
- Potential breaking changes

**IMPORTANT**: If the code is already well-structured (classes are focused, methods are reasonably sized, good separation of concerns), respond with:

```
NO_REFACTORING_NEEDED

Reason: The code structure is already good with appropriate separation of concerns.
Classes are reasonably sized and focused on single responsibilities.
```

Be specific and reference exact class/method names from the structure data.
"""

    print("\n" + "="*80)
    print("🤖 Calling LLM for refactoring analysis...")
    print("="*80)
    
    # Call the LLM
    plan = call_copilot_api(prompt)
    
    if not plan:
        print("\n❌ Failed to get LLM response")
        return False
    
    print("\n✅ Analysis complete!")
    
    # Check if no refactoring needed
    if "NO_REFACTORING_NEEDED" in plan:
        print("\n" + "="*80)
        print("⏭️  Code is already well-structured")
        print("="*80)
    
    # Save the plan
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"# Class Refactoring Plan: {Path(source_file).name}\n\n")
            f.write(plan)
        
        print(f"\n✅ Refactoring plan saved: {output_file}")
        
        # Show preview
        lines = plan.split('\n')
        print(f"\nPreview (first 40 lines):")
        print("-" * 80)
        for line in lines[:40]:
            print(line)
        if len(lines) > 40:
            print(f"... ({len(lines) - 40} more lines)")
        print("-" * 80)
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving plan: {e}")
        return False


def main():
    """Main entry point - load structure from Step 3 output."""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python class_refactor_planner.py <structure_json_file>")
        print("Example: python class_refactor_planner.py refactoring_output/step3_code_structure.json")
        sys.exit(1)
    
    structure_file = sys.argv[1]
    
    if not Path(structure_file).exists():
        print(f"❌ Structure file not found: {structure_file}")
        sys.exit(1)
    
    # Load the structure data from Step 3
    try:
        with open(structure_file, 'r', encoding='utf-8') as f:
            structure_data = json.load(f)
    except Exception as e:
        print(f"❌ Error reading structure file: {e}")
        sys.exit(1)
    
    # Determine output file
    output_file = "refactoring_output/step5_refactoring_plan.md"
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    
    success = generate_class_refactoring_plan(structure_data, output_file)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
