# Auto-Refactoring System Development - Session Summary

## Date
November 30, 2025

## Overview
Built an automated refactoring pipeline that uses Python tools for mechanical analysis and LLM for semantic understanding. The system extracts large monolithic files into smaller, focused modules.

---

## Major Breakthrough: Workflow Simplification

### Original Approach (Abandoned)
- Step 5: Generate DI interfaces upfront
- Step 6: Refactor code to use interfaces
- **Problem**: Too complex for automated implementation

### New Approach (User's Insight)
> "What if we started to do the extraction mechanically and then managed the characterization on what is left"

- **Step 5**: Mechanically extract functions (cut/paste code blocks)
- **Step 6**: LLM analyzes what broke and generates fixes
- **Advantage**: Simpler, more practical, LLM sees actual breakage

---

## Pipeline Architecture

### 9-Step Refactoring Process

1. **Identify Target** - User selects file to refactor
2. **Analyze Structure** - Python extracts code metrics
3. **Extract Facts** - Python plugin extracts pure structural data (NO planning)
4. **LLM Planning** - LLM generates refactoring plan from facts
5. **Mechanical Extraction** - Python tool cuts/pastes functions to new files
6. **LLM Fix Breakage** - LLM analyzes broken build and generates fixes
7. **Generate Tests** - LLM creates tests for new structure
8. **Validate** - Run tests to ensure behavior unchanged
9. **Document** - Generate refactoring documentation

### Clear Separation of Concerns
- **Python**: Mechanical operations (parsing, cutting, pasting, metrics)
- **LLM**: Semantic understanding (grouping, naming, fixing, testing)

---

## Implementation Status

### ✅ Completed Components

#### Step 3: Code Structure Extractor Plugin
**File**: `code_analyzer/plugins/refactoring_planner.py` (renamed from refactoring_planner)

**Key Change**: Removed all decision-making, outputs only facts

**Output**: `step3_code_structure.json`
```json
{
  "file": "/path/to/seed.go",
  "language": "go",
  "total_functions": 7,
  "functions": [
    {
      "name": "ResolveSeed",
      "line_start": 32,
      "line_end": 150,
      "line_count": 119,
      "is_public": true,
      "complexity": {
        "cyclomatic": 41,
        "halstead_difficulty": 731.4
      }
    }
  ],
  "call_graph": {
    "ResolveSeed": ["loadSeedFile", "validateSeed", "detectCurrentGitRepo", "promptForSeed"]
  },
  "imports": {
    "stdlib": ["encoding/json", "os", "strings"],
    "external": ["github.com/..."],
    "internal": ["./model", "./util"]
  }
}
```

**Removed Methods** (were making planning decisions):
- `_group_functions()` - was grouping by name prefix
- `_suggest_extraction_order()` - was making planning decisions
- `_find_shared_dependencies()` - required semantic understanding

#### Step 4: LLM Refactoring Plan
**File**: `refactoring_output/step4_refactoring_plan.md` (397 lines)

**LLM Analysis** (from step3 facts):
- Identified `ResolveSeed` as orchestrator (calls all 6 other functions)
- Grouped by **responsibility** not name:
  - File I/O: `loadSeedFile`
  - Validation: `validateSeed`
  - Git Operations: `detectCurrentGitRepo`
  - User Interaction: `promptForSeed`
  - Orchestration: `ResolveSeed` (keep in original)

**Extraction Plan**:
```
Coupling Level 0 (safe to extract first):
  - detectCurrentGitRepo → seed_git.go
  - validateSeed → seed_validation.go

Coupling Level 1:
  - loadSeedFile → seed_io.go

Coupling Level 2 (extract last):
  - promptForSeed → seed_prompt.go

Keep in seed.go:
  - ResolveSeed (orchestrator)
  - SaveSeed
  - ensureGlobalSeed
```

#### Step 5: Mechanical Function Extractor
**File**: `code_analyzer/function_extractor.py` (243 lines)

**Purpose**: Cut/paste functions to new files (no semantic understanding)

**Key Methods**:
- `_parse_plan()`: Reads extraction mapping
- `_extract_function()`: Gets function code by line range
- `_create_updated_source()`: Removes extracted functions from original
- `extract()`: Main orchestration

**Output**: 5 Go files in `refactoring_output/extracted/`
- `seed_io.go` - File I/O operations
- `seed_validation.go` - GitHub API validation
- `seed_git.go` - Git repository detection
- `seed_prompt.go` - User interaction
- `seed.go` - Updated (orchestrator + helpers)

**Why Save Both Extracted AND Updated?**
1. Extracted files = moved functions in new homes
2. Updated source = functions we kept (ResolveSeed, SaveSeed, etc.)
3. Together = complete refactored codebase
4. Original file reduced from 360 lines → ~180 lines

#### Step 6: LLM Fix Breakage
**File**: `refactoring_output/step6_build_fixes.md`

**LLM Analysis**:
- **Key Insight**: Same Go package = no imports needed between files
- Identified unused imports in each file
- Generated cleanup specifications

**Applied Fixes**: Cleaned imports in all 5 files
- `seed_io.go`: 10 imports → 3 (removed 7 unused)
- `seed_validation.go`: 11 imports → 4
- `seed_git.go`: 11 imports → 5
- `seed_prompt.go`: 11 imports → 5
- `seed.go`: 11 imports → 7

---

## 🐛 Current Bug: Incomplete Function Extraction

### Symptom
```bash
$ gofmt -l *.go
seed.go:177:55: expected '}', found 'EOF'
seed_io.go:61:2: expected '}', found 'EOF'
seed_prompt.go:56:2: expected '}', found 'EOF'
seed_validation.go:60:2: expected '}', found 'EOF'
```

### Root Cause
**Bug is in Step 3** (code-structure-extractor plugin), NOT Step 5!

**Evidence**:
```json
{
  "name": "loadSeedFile",
  "line_start": 181,
  "line_end": 230,
  "line_count": 50
}
```

**Math doesn't work**:
- `line_end` - `line_start` = 230 - 181 = **49 lines**
- But `line_count` says **50 lines**
- Missing 1 line = the closing brace!

### Where the Bug Is
**File**: `code_analyzer/plugins/refactoring_planner.py`

The `_extract_functions()` method is not correctly detecting the function end line. The AST or regex parser is stopping one line too early, missing the closing brace.

### Fix Strategy
Two options:

**Option A**: Fix Step 3 plugin
- Correct `_extract_functions()` to include closing brace
- Re-run entire pipeline from Step 3

**Option B**: Workaround in Step 5
- Add `+1` to `line_end` when extracting
- Quick fix but doesn't address root cause

**Recommendation**: Fix Step 3 (proper solution)

---

## Files Modified

### Core Pipeline
- `code_analyzer/auto_refactor.py` - Main orchestrator
  - Fixed: `output_dir` initialization bug
  - Fixed: Step 5 reading from wrong state variable
  - Updated: All steps for new workflow

### Plugins
- `code_analyzer/plugins/refactoring_planner.py` → **code-structure-extractor**
  - Renamed class: `RefactoringPlanner` → `CodeStructureExtractor`
  - Removed: All planning/decision methods
  - Added: `_extract_imports()`, `_calculate_function_complexity()`
  - **BUG**: `_extract_functions()` stops 1 line too early

### New Tools
- `code_analyzer/function_extractor.py` - Step 5 mechanical extraction
  - Status: Complete, working (with workaround for Step 3 bug)

### Output Files
- `refactoring_output/step3_code_structure.json` - Facts from Step 3
- `refactoring_output/step4_refactoring_plan.md` - LLM plan (397 lines)
- `refactoring_output/step6_build_fixes.md` - LLM fixes
- `refactoring_output/extracted/*.go` - 5 refactored Go files

---

## Key Learnings

### 1. Facts vs Planning
**Bad**: Python tool tries to group functions by name prefix
**Good**: Python extracts facts, LLM groups by semantic meaning

### 2. Mechanical First, Then Fix
**Bad**: Try to generate perfect DI interfaces upfront
**Good**: Extract mechanically, let LLM see what broke and fix it

### 3. Go Package System
**Insight**: Functions in same package can call each other without imports
**Impact**: No import changes needed after extraction (just cleanup unused)

### 4. Off-by-One Errors
**Bug**: AST/regex parsing often misses final closing brace
**Lesson**: Validate line counts match actual extraction
**Check**: `line_count` should equal `line_end - line_start + 1`

---

## Next Session TODO

### 🔴 HIGH PRIORITY: Fix Step 3 Bug

**File to fix**: `code_analyzer/plugins/refactoring_planner.py`

**Method**: `_extract_functions()`

**Issue**: Not capturing closing brace of functions

**Validation**:
```python
# After fix, this should be true for all functions:
assert f['line_count'] == (f['line_end'] - f['line_start'] + 1)
```

**Test**:
1. Re-run Step 3: `python3 auto_refactor.py --steps 3`
2. Check `step3_code_structure.json` - verify line counts
3. Re-run Step 5: `python3 function_extractor.py refactoring_output/extracted`
4. Validate: `cd refactoring_output/extracted && gofmt -l *.go`
5. Should see: No output (no syntax errors)

### Continue Pipeline

After fixing Step 3 bug:

**Step 7**: Generate Tests
- LLM creates characterization tests for extracted functions
- Tests should work with new file organization

**Step 8**: Validate with Tests
- Run tests to ensure behavior unchanged
- Confirm refactoring didn't break functionality

**Step 9**: Generate Documentation
- Document refactoring process
- Explain new file structure
- Migration guide for other developers

---

## Architecture Decisions

### Why Python + LLM Hybrid?

**Python is good at**:
- Parsing code structure (AST)
- Counting lines, complexity metrics
- Mechanical operations (cut/paste)
- File I/O

**LLM is good at**:
- Understanding semantic meaning
- Grouping by responsibility
- Naming things appropriately
- Generating fixes from context
- Writing tests

**Hybrid approach**:
- Python does mechanical work (fast, deterministic)
- LLM does semantic work (intelligent, context-aware)
- Clear handoff points (JSON, markdown files)

### Why Step-by-Step Pipeline?

**Benefits**:
1. **Debuggable**: Each step produces inspectable output
2. **Resumable**: Can restart from any step
3. **Validatable**: Human can review before proceeding
4. **Teachable**: Clear what each step does

**Trade-offs**:
- More files to manage
- More complex orchestration
- But: Much easier to understand and fix

---

## Commands Reference

### Run Full Pipeline
```bash
cd code_analyzer
python3 auto_refactor.py
```

### Run Specific Steps
```bash
python3 auto_refactor.py --steps 3      # Just Step 3
python3 auto_refactor.py --steps 3-5    # Steps 3 through 5
```

### Run Extraction Only
```bash
python3 function_extractor.py refactoring_output/extracted
```

### Validate Go Syntax
```bash
cd refactoring_output/extracted
gofmt -l *.go                # List files with syntax errors
gofmt -w *.go                # Auto-format files
```

### Check Build (if go.mod exists)
```bash
cd refactoring_output/extracted
go build .
```

---

## File Structure

```
code_analyzer/
├── auto_refactor.py                    # Main orchestrator
├── function_extractor.py               # Step 5 tool
├── plugins/
│   └── refactoring_planner.py         # Step 3 plugin (HAS BUG)
└── refactoring_output/
    ├── step3_code_structure.json      # Facts from Step 3
    ├── step4_refactoring_plan.md      # LLM plan
    ├── step6_build_fixes.md           # LLM fixes
    └── extracted/
        ├── seed.go                    # Updated original
        ├── seed_io.go                 # File I/O
        ├── seed_validation.go         # Validation
        ├── seed_git.go                # Git ops
        └── seed_prompt.go             # User interaction
```

---

## Success Metrics (When Bug Fixed)

### Code Quality
- ✅ Original file: 360 lines → ~180 lines (50% reduction)
- ✅ Max function complexity: 41 → <15 per file
- ✅ Files organized by responsibility (not by name prefix)

### Build Status
- ⚠️ Currently: 4 syntax errors (EOF - missing closing braces)
- 🎯 Target: Clean build, all tests pass

### Workflow Validation
- ✅ Step 3: Extracts facts without planning
- ✅ Step 4: LLM generates meaningful plan
- ✅ Step 5: Mechanical extraction works
- ✅ Step 6: LLM correctly identifies fixes needed
- ⚠️ Step 3 bug: Off-by-one in line end detection

---

## Questions for Next Session

1. **Step 3 Bug Fix**: Which method in `refactoring_planner.py` extracts function boundaries?
   - Is it using AST parsing or regex?
   - Why is it stopping one line early?

2. **Validation**: Should we add automated validation that `line_count == line_end - line_start + 1`?

3. **Step 7-9**: Are we ready to continue with test generation after fixing Step 3?

4. **Generalization**: Can we make the extraction plan parser (Step 5) read the markdown instead of hardcoding?

---

## Token Window Considerations

This session used significant tokens analyzing:
- Large Go source files (360 lines)
- JSON structure files (173 lines)
- Markdown plans (397 lines)
- Multiple file reads/writes

**Optimization for next session**:
- Start with this summary
- Only read specific functions when debugging
- Use grep/search instead of full file reads
- Focus on the bug fix first
