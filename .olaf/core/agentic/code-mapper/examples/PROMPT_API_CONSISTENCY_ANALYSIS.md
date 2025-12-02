# Prompt: API Consistency Analysis Across Module

**Source:** PROMPTS.md - API Naming & Signature Improvement Prompts - Prompt 4

---

## Prompt Text

```
Analyze API consistency across all public functions in [MODULE/PACKAGE]:

1. Run: python run.py --foundation . --output-dir ./analysis
2. Extract all public function signatures from CODE_MAP.md in [MODULE]
3. Analyze for consistency issues:
   
   **Naming Conventions:**
   - Verb patterns (get/fetch/retrieve inconsistency)
   - Noun patterns (User/UserData/UserInfo inconsistency)
   - Prefix/suffix usage (isValid vs validateX)
   
   **Parameter Patterns:**
   - Parameter order variations for similar functions
   - Different names for same concept (id/userId/userID)
   - Inconsistent optional parameter handling
   
   **Return Patterns:**
   - Error handling (exceptions vs error returns vs null)
   - Success indicators (boolean vs object vs void)
   - Async patterns (callbacks vs promises vs async/await)

4. Group inconsistencies by severity:
   
   **High Impact:**
   - Same functionality, different names (confuses users)
   - Inconsistent error handling (breaks expectations)
   
   **Medium Impact:**
   - Parameter order differences (error-prone)
   - Naming pattern variations (reduces discoverability)
   
   **Low Impact:**
   - Minor naming inconsistencies
   - Style variations

5. For each HIGH impact inconsistency:
   a. Identify the "canonical" pattern (most used or best practice)
   b. List all functions that deviate
   c. For each deviation, run:
      python run.py --impact-query "[FILE]:[FUNCTION]"
   d. Generate unified API proposal
   e. Provide impact analysis using TEMPLATE_API_IMPACT_ANALYSIS.md

6. Create consistency improvement roadmap:
   - Immediate: Fix high-impact inconsistencies
   - Next: Address medium-impact issues
   - Future: Polish low-impact variations

Output: Detailed report with specific rename/redesign proposals for each inconsistency.
```

---

## Example Execution

**Target Modules:** `internal/collections`, `internal/config`, `internal/githubx` (Go CLI)

### Step 1: Foundation Analysis

```bash
cd /c/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf
python /c/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/agentic/code-mapper/run.py \
  --foundation . \
  --output-dir ./analysis
```

**Generated:**
- ✅ CODE_MAP.md with 9 public functions across 3 modules

### Step 2: Extract Public Signatures

**From CODE_MAP.md:**

```go
// internal/collections
func FetchCollectionsForRepo(owner, repo, branch, token, localFallbackPath string, verbose bool) (*CollectionsFile, error)
func Resolve(repos []RepoRef, token string, localFallbackPath string, verbose bool, preferredBranch string) (map[string]Collection, map[string]RepoRef, error)

// internal/config
func LoadRegistry(owner, repo, branch, token string) (*Registry, error)
func LocalFallback(rootedPath string) (*Registry, error)

// internal/githubx
func GetJSON(r Repo, path, ref, token string, out any) error
func GetRaw(r Repo, path, ref, token string) ([]byte, error)
func ListDir(r Repo, path, ref, token string) ([]DirEntry, error)
func DefaultBranch(r Repo, token string) (string, error)
func RepoExists(r Repo, token string) (bool, error)
```

### Step 3: Identify Inconsistencies

**🔴 HIGH IMPACT: GitHub Repository Reference Pattern**

| Function | Pattern | Parameters |
|----------|---------|------------|
| `FetchCollectionsForRepo` | Individual strings | `owner, repo, branch, token` (4 params) |
| `LoadRegistry` | Individual strings | `owner, repo, branch, token` (4 params) |
| `GetJSON`, `GetRaw`, `ListDir` | Struct-based | `r Repo` (1 param) |
| `Resolve` | Struct array | `repos []RepoRef` |

**Impact:** 56% of APIs use different patterns (5 of 9 functions)

**🟡 MEDIUM IMPACT: Verb Inconsistency**

| Function | Verb |
|----------|------|
| `FetchCollectionsForRepo` | **Fetch** |
| `LoadRegistry` | **Load** |
| `GetJSON`, `GetRaw` | **Get** |

All mean "retrieve from remote" but use different verbs.

**🟡 MEDIUM IMPACT: Parameter Name Variations**

| Function | Repo Name Param | Branch Param |
|----------|----------------|--------------|
| `FetchCollectionsForRepo` | `repo` | `branch` |
| `Repo` struct | `Name` | - |
| `GetJSON`, `GetRaw` | - | `ref` |

### Step 4: Impact Analysis for HIGH Issue

```bash
python run.py --impact-query "internal/collections/collections.go:FetchCollectionsForRepo"
python run.py --impact-query "internal/config/config.go:LoadRegistry"
```

**Results:**
- `FetchCollectionsForRepo`: 2 callers (1 production, 1 test)
- `LoadRegistry`: [would need to run to see]

### Step 5: Canonical Pattern & Unified Proposal

**Recommended Pattern: Struct-based (RepoRef)**

```go
// Canonical type (already exists in model package)
type RepoRef struct {
    Owner  string
    Repo   string  // Standardize on "Repo" (not "Name")
    Ref    string  // Standardize on "Ref" (not "Branch")
    Token  string
}

// Refactored functions
func FetchCollections(ref RepoRef, localFallbackPath string, verbose bool) (*CollectionsFile, error)
func FetchRegistry(ref RepoRef) (*Registry, error)  // Also renamed Load → Fetch
```

**Benefits:**
- ✅ Reduces 6 params → 3 params
- ✅ Type-safe (can't mix up owner/repo)
- ✅ Consistent across all modules
- ✅ Self-documenting at call sites

### Step 6: Consistency Improvement Roadmap

**🚀 Immediate (High Priority):**
- Standardize on `RepoRef` struct
- Update 5 functions
- Files affected: 6

**🔄 Next Phase (Medium Priority):**
- Rename `LoadRegistry` → `FetchRegistry`
- Standardize parameter names (`repo`, `ref`)

**🎨 Final Phase (Low Priority):**
- Standardize parameter order
- Polish documentation

---

## Generated Report

**See:** `EXAMPLE_API_CONSISTENCY_ANALYSIS.md`

**Key Sections:**
1. ✅ **Current State:** 9 APIs analyzed, 1 CRITICAL + 3 MEDIUM + 2 LOW issues
2. 📊 **Statistics:** 56% inconsistency rate in repo reference pattern
3. 🎯 **Canonical Patterns:** Struct-based recommended
4. 📋 **Impact Assessment:** 5 functions affected, 6 files to modify
5. 🛣️ **Roadmap:** Phased improvement plan (Immediate/Next/Future)
6. ✅ **Decision:** PROCEED with struct-based refactoring

---

## Severity Classification

### 🔴 **HIGH Impact** (User Confusion)
- Same functionality, different patterns (strings vs structs)
- Inconsistent error handling across similar functions
- Breaking user expectations

### 🟡 **MEDIUM Impact** (Error-Prone)
- Parameter order variations
- Verb inconsistencies (Fetch/Load/Get)
- Parameter name variations (repo/Name, branch/ref)

### 🟢 **LOW Impact** (Polish)
- Minor naming inconsistencies
- Token parameter placement
- Style variations

---

## Files Generated

1. **PROMPT_API_CONSISTENCY_ANALYSIS.md** ← This file (the prompt)
2. **EXAMPLE_API_CONSISTENCY_ANALYSIS.md** - Real analysis output
3. **TEMPLATE_API_IMPACT_ANALYSIS.md** - Template for formatting impact sections

---

## Usage Pattern

**When to use this prompt:**
- Before releasing a public API
- During code review to catch inconsistencies
- Refactoring legacy modules
- Onboarding new developers (document conventions)
- Planning API v2.0

**Expected outcome:**
- Comprehensive consistency report
- Severity-based prioritization
- Canonical pattern recommendations
- Impact analysis for each change
- Phased improvement roadmap
- Clear decision (PROCEED/DEFER/REJECT)

---

## Related Prompts

- **Prompt 1:** Signature Quality Analysis - Individual function deep-dive
- **Prompt 2:** Function Name Clarity Audit - Name quality categorization
- **Prompt 5:** Combined Naming + Impact Workflow - Step-by-step improvement
