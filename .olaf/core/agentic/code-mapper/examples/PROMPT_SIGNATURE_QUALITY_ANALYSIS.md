# Prompt: Signature Quality Analysis

**Source:** PROMPTS.md - API Naming & Signature Improvement Prompts - Prompt 1

---

## Prompt Text

```
Please analyze the function/method signatures in [FILE/MODULE] for naming and design quality:

1. Run: python run.py --foundation . --output-dir ./analysis
2. Review CODE_MAP.md for [FILE] to identify all function/method signatures
3. For each public API function/method, evaluate:
   - **Parameter Names:** Are they clear and descriptive?
   - **Function Name:** Does it accurately describe what it does?
   - **Parameter Count:** Too many parameters (>5 suggests design issue)?
   - **Parameter Types:** Are boolean flags hiding multiple behaviors?
   - **Return Type:** Is it clear what's being returned?
   - **Consistency:** Does it follow naming conventions in the codebase?

4. Identify signatures that would benefit from improvement:
   - Vague names (e.g., `process`, `handle`, `data`, `temp`)
   - Too many parameters suggesting need for options struct/object
   - Boolean parameters indicating different behaviors
   - Inconsistent naming with similar functions

5. For EACH problematic signature found, run:
   python run.py --impact-query "[FILE]:[FUNCTION_NAME]"
   python run.py --contextual-read "[FILE]:[FUNCTION_NAME]" --show-related-code

6. Generate improvement report using TEMPLATE_API_IMPACT_ANALYSIS.md structure:
   - Current signature with issues highlighted
   - Proposed improved signature(s) with rationale
   - Impact analysis (callers affected, risk level)
   - Migration strategy (if breaking change)
   - Backward compatibility approach (if applicable)

Output format: Follow TEMPLATE_API_IMPACT_ANALYSIS.md for each proposed change.
```

---

## Example Execution

**Target Function:** `FetchCollectionsForRepo` in `internal/collections/collections.go`

### Step 1: Foundation Analysis
```bash
cd /c/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf
python /c/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/agentic/code-mapper/run.py \
  --foundation . \
  --output-dir ./analysis
```

**Output:**
- ✅ `analysis/PROJECT_STRUCTURE.md` - Directory layout
- ✅ `analysis/CODE_MAP.md` - All function signatures
- ✅ `analysis/STRUCTURAL_FILES.md` - Infrastructure files

### Step 2: Review CODE_MAP.md

**Found in CODE_MAP.md (Line 82):**
```go
func FetchCollectionsForRepo(owner, repo, branch, token, localFallbackPath string, verbose bool) (*CollectionsFile, error)
```

### Step 3: Evaluate Signature Quality

| Criterion | Assessment | Rating |
|-----------|------------|--------|
| Parameter Names | Clear and descriptive | ✅ 8/10 |
| Function Name | Redundant "ForRepo" suffix | ⚠️ 7/10 |
| Parameter Count | 6 parameters (borderline high) | ⚠️ Borderline |
| Parameter Types | No primitive obsession issues | ✅ Good |
| Return Type | Idiomatic Go (`*Type, error`) | ✅ Clear |
| Consistency | Standard pattern in codebase | ⚠️ Moderate |

**Issues Identified:**
1. **Function name redundancy** (Priority: LOW)
2. **High parameter count** (Priority: MEDIUM) - 6 parameters

### Step 4: Run Impact Analysis

```bash
python run.py --impact-query "internal/collections/collections.go:FetchCollectionsForRepo"
```

**Results:**
- **Callers:** 2 files
  - `internal/collections/resolve.go` (production)
  - `internal/collections/collections_test.go` (tests)
- **Risk Level:** LOW-MEDIUM (internal package, 2 callers)

### Step 5: Run Contextual Read

```bash
python run.py --contextual-read "internal/collections/collections.go:FetchCollectionsForRepo" --show-related-code
```

**Key Finding:**
- Caller in `resolve.go` has a `RepoRef` struct with `Owner`, `Repo`, `Branch` fields
- Function signature unpacks this struct into individual parameters (inefficient)

### Step 6: Generate Improvement Report

**See:** `EXAMPLE_SIGNATURE_QUALITY_ANALYSIS.md`

**Key Recommendations:**
1. **Option A:** Rename to `FetchCollections` (minimal change)
2. **Option B:** Introduce `FetchOptions` struct (6→1 parameter)
3. **Option C:** Use existing `RepoRef` struct (6→3 parameters) ⭐ **RECOMMENDED**

**Selected Approach:** Option C
- Reduces parameters from 6 → 3
- Leverages existing domain type
- Minimal caller impact (caller already has `RepoRef`)
- More idiomatic Go

---

## Output Template Reference

Use **TEMPLATE_SIGNATURE_QUALITY_ANALYSIS.md** to structure your analysis report with:

1. Current Signature Analysis
2. Signature Quality Evaluation
3. Issues Identified
4. Impact Analysis
5. Proposed Improvements (multiple options)
6. Recommended Action
7. Risk Assessment
8. Summary
9. References

---

## Files Generated

1. **PROMPT_SIGNATURE_QUALITY_ANALYSIS.md** ← This file (the prompt)
2. **EXAMPLE_SIGNATURE_QUALITY_ANALYSIS.md** - Real analysis output
3. **TEMPLATE_SIGNATURE_QUALITY_ANALYSIS.md** - Blank template for future analyses

---

## Usage Pattern

**When to use this prompt:**
- Auditing API quality before public release
- Code review identifying poorly designed signatures
- Refactoring legacy code with many parameters
- Ensuring consistency across module APIs
- Before making breaking changes to understand impact

**Expected outcome:**
- Detailed analysis of signature quality
- Multiple improvement options with trade-offs
- Impact assessment for each option
- Clear recommendation with implementation steps
- Migration strategy for breaking changes
