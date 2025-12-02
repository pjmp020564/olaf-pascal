# -*- coding: utf-8 -*-
"""
Function Extractor - Step 5

Mechanically extracts functions from a monolithic file to new files
based on the refactoring plan from Step 4.

This is MECHANICAL extraction - no semantic understanding needed:
1. Read source file
2. Cut out function code blocks
3. Paste into new files
4. Update imports in source file

WILL BREAK THE BUILD - that's expected!
Step 6 will fix the breakage.
"""

import re
import sys
from pathlib import Path
from typing import List, Dict, Any
import json

# Ensure UTF-8 output on Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')


class FunctionExtractor:
    
    def __init__(self, structure_file: str, plan_file: str):
        """
        Args:
            structure_file: Path to step3_code_structure.json
            plan_file: Path to step4_refactoring_plan.md
        """
        with open(structure_file, 'r') as f:
            self.structure = json.load(f)
        
        self.source_file = self.structure['file']
        self.language = self.structure['language']
        self.functions = self.structure['functions']
        
        # Read source file
        with open(self.source_file, 'r') as f:
            self.source_lines = f.readlines()
        
        # Parse plan to determine extraction mapping
        self.extraction_plan = self._parse_plan(plan_file)
    
    def _parse_plan(self, plan_file: str) -> Dict[str, List[str]]:
        """
        Parse the markdown plan to extract which functions go to which files.
        
        Reads the refactoring plan markdown and extracts:
        - Which functions should be extracted to which new files
        - Which functions should remain in the original file
        """
        extraction_map = {}
        
        try:
            with open(plan_file, 'r', encoding='utf-8') as f:
                plan_content = f.read()
            
            # Parse markdown sections like:
            # ### New File: `module_name.ext`
            # **Functions:**
            # - functionName1
            # - functionName2
            
            import re
            
            # Find all "New File" sections
            file_pattern = r'###\s+New\s+File:\s+`([^`]+)`'
            function_pattern = r'^\s*[-*]\s+`?(\w+)`?'
            
            current_file = None
            in_functions_section = False
            
            for line in plan_content.split('\n'):
                # Check for new file section
                file_match = re.match(file_pattern, line)
                if file_match:
                    current_file = file_match.group(1)
                    extraction_map[current_file] = []
                    in_functions_section = False
                    continue
                
                # Check if we're in the functions list
                if '**Functions:**' in line or '**functions:**' in line.lower():
                    in_functions_section = True
                    continue
                
                # If we hit another section header, stop collecting functions
                if line.startswith('#') or line.startswith('**') and '**:' in line:
                    if '**Functions:**' not in line and '**functions:**' not in line.lower():
                        in_functions_section = False
                
                # Collect function names
                if in_functions_section and current_file:
                    func_match = re.match(function_pattern, line)
                    if func_match:
                        func_name = func_match.group(1)
                        extraction_map[current_file].append(func_name)
            
            # Also find functions to keep in original file
            keep_pattern = r'###\s+Original\s+File.*|###\s+Keep\s+in\s+Original.*|###\s+Remaining.*'
            original_file = Path(self.source_file).name
            
            in_original_section = False
            in_functions_section = False
            
            for line in plan_content.split('\n'):
                if re.match(keep_pattern, line, re.IGNORECASE):
                    in_original_section = True
                    extraction_map[original_file] = []
                    in_functions_section = False
                    continue
                
                if in_original_section:
                    if '**Functions:**' in line or '**functions:**' in line.lower():
                        in_functions_section = True
                        continue
                    
                    if line.startswith('#'):
                        in_original_section = False
                        in_functions_section = False
                    
                    if in_functions_section:
                        func_match = re.match(function_pattern, line)
                        if func_match:
                            func_name = func_match.group(1)
                            extraction_map[original_file].append(func_name)
            
            print(f"\\n📋 Parsed extraction plan from {plan_file}:")
            for file, funcs in extraction_map.items():
                print(f"  • {file}: {', '.join(funcs) if funcs else '(empty)'}")
            
            return extraction_map
            
        except Exception as e:
            print(f"⚠️  Error parsing plan file: {e}")
            print(f"Using fallback: keeping all functions in original file")
            # Fallback: keep everything in original file
            original_file = Path(self.source_file).name
            return {original_file: [f['name'] for f in self.functions]}
    
    def extract(self, output_dir: str) -> Dict[str, str]:
        """
        Extract functions to new files.
        
        Returns:
            Dict mapping filename to file content
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)
        
        results = {}
        
        # Get package name from source
        package_name = self._get_package_name()
        
        # Extract imports from source
        imports = self._extract_imports()
        
        # For each target file (except source)
        for target_file, func_names in self.extraction_plan.items():
            if target_file == "seed.go":
                continue  # Skip the original file for now
            
            print(f"\n📦 Creating {target_file}")
            
            # Build new file content
            content_parts = [
                f"package {package_name}\n",
                "\n",
                imports,  # Copy all imports (we'll have unused ones, but that's OK)
                "\n",
            ]
            
            # Extract each function
            for func_name in func_names:
                func_code = self._extract_function(func_name)
                if func_code:
                    content_parts.append(func_code)
                    content_parts.append("\n")
                    print(f"  ✅ Extracted: {func_name}")
                else:
                    print(f"  ❌ Not found: {func_name}")
            
            # Write to file
            file_path = output_dir / target_file
            file_content = "".join(content_parts)
            
            with open(file_path, 'w') as f:
                f.write(file_content)
            
            results[target_file] = file_content
        
        # Create updated source file (with extracted functions removed)
        # We save BOTH the extracted files AND the updated original because:
        # 1. Extracted files contain the moved functions in their new homes
        # 2. Updated source still contains functions we're keeping (ResolveSeed, SaveSeed, etc.)
        # 3. Together they form the complete refactored codebase
        # 4. The original file is reduced in size and complexity
        updated_source = self._create_updated_source()
        source_path = output_dir / "seed.go"
        with open(source_path, 'w') as f:
            f.write(updated_source)
        
        results["seed.go"] = updated_source
        print(f"\n📝 Updated seed.go (removed extracted functions)")
        
        return results
    
    def _get_package_name(self) -> str:
        """Extract package name from source file"""
        for line in self.source_lines:
            if line.strip().startswith("package "):
                return line.strip().split()[1]
        return "config"  # Default
    
    def _extract_imports(self) -> str:
        """Extract import block from source file"""
        import_lines = []
        in_import = False
        
        for line in self.source_lines:
            if line.strip().startswith("import "):
                in_import = True
            
            if in_import:
                import_lines.append(line)
                
                # End of import block
                if line.strip() == ")":
                    break
                elif line.strip().startswith("import ") and '"' in line:
                    # Single-line import
                    break
        
        return "".join(import_lines)
    
    def _extract_function(self, func_name: str) -> str:
        """Extract a single function's code"""
        # Find function metadata
        func_meta = None
        for f in self.functions:
            if f['name'] == func_name:
                func_meta = f
                break
        
        if not func_meta:
            return ""
        
        # Extract lines (1-indexed in metadata, 0-indexed in list)
        # line_end is inclusive, so we need +1 for Python slicing
        start_line = func_meta['line_start'] - 1
        end_line = func_meta['line_end']  # Inclusive, so add 1 for slice
        
        func_lines = self.source_lines[start_line:end_line]
        return "".join(func_lines)
    
    def _create_updated_source(self) -> str:
        """Create updated source file with extracted functions removed"""
        # Functions to keep in source file
        keep_functions = set(self.extraction_plan.get("seed.go", []))
        
        # Build new source by including only:
        # - Package declaration
        # - Imports
        # - Constants
        # - Functions to keep
        
        result = []
        
        # Track which lines we're keeping
        keep_lines = set()
        
        # Add all lines up to first function
        first_func = min(self.functions, key=lambda f: f['line_start'])
        for i in range(first_func['line_start'] - 1):
            keep_lines.add(i)
        
        # Add lines for functions we're keeping
        for func in self.functions:
            if func['name'] in keep_functions:
                for i in range(func['line_start'] - 1, func['line_end']):
                    keep_lines.add(i)
        
        # Build result
        for i, line in enumerate(self.source_lines):
            if i in keep_lines:
                result.append(line)
        
        return "".join(result)


if __name__ == "__main__":
    import sys
    
    print("="*60)
    print("  STEP 6: MECHANICAL FUNCTION EXTRACTION")
    print("="*60)
    
    # Load structure and plan
    extractor = FunctionExtractor(
        structure_file="refactoring_output/step3_code_structure.json",
        plan_file="refactoring_output/step5_refactoring_plan.md"
    )
    
    # Extract to the SAME directory as the source file (in-place refactoring)
    # This modifies the ACTUAL source repository, not a local copy
    source_path = Path(extractor.source_file)
    output_dir = source_path.parent
    
    print(f"\n📂 Source File: {extractor.source_file}")
    print(f"📤 Target Directory (SOURCE REPO): {output_dir}")
    print(f"📋 Total functions: {len(extractor.functions)}")
    print(f"📤 Extraction plan: {len(extractor.extraction_plan)} files")
    print(f"\n⚠️  WARNING: This will MODIFY files in the source repository!")
    print(f"⚠️  Make sure you have committed or backed up your work.\n")
    
    # Extract - this writes directly to the source repository
    results = extractor.extract(str(output_dir))
    
    print("\n" + "="*60)
    print("✅ EXTRACTION COMPLETE - FILES MODIFIED IN SOURCE REPO")
    print("="*60)
    print(f"\nCreated/Modified {len(results)} files in:")
    print(f"  {output_dir}/")
    print("\nModified files:")
    for filename in sorted(results.keys()):
        filepath = output_dir / filename
        print(f"  ✅ {filepath}")
    print("\n⚠️  BUILD WILL BE BROKEN - this is expected!")
    print("Next: Step 7 will analyze build errors and generate fixes")
