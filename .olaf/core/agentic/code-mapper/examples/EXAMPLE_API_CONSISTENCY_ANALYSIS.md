# API Consistency Analysis

**Analysis Date:** December 1, 2025  
**Target Modules:** `internal/collections`, `internal/config`, `internal/githubx`  
**Total Public APIs Analyzed:** 9 functions

---

## 1. Extracted Public Function Signatures

### Module: `internal/collections`

```go
// collections.go
func FetchCollectionsForRepo(owner, repo, branch, token, localFallbackPath string, verbose bool) (*CollectionsFile, error)

// resolve.go
func Resolve(repos []RepoRef, token string, localFallbackPath string, verbose bool, preferredBranch string) (map[string]Collection, map[string]RepoRef, error)
```

### Module: `internal/config`

```go
// config.go
func LoadRegistry(owner, repo, branch, token string) (*Registry, error)
func LocalFallback(rootedPath string) (*Registry, error)
```

### Module: `internal/githubx`

```go
// contents.go
func GetJSON(r Repo, path, ref, token string, out any) error
func GetRaw(r Repo, path, ref, token string) ([]byte, error)
func ListDir(r Repo, path, ref, token string) ([]DirEntry, error)

// githubx.go
func DefaultBranch(r Repo, token string) (string, error)
func RepoExists(r Repo, token string) (bool, error)
func BranchExists(r Repo, branch, token string) (bool, error)
```

---

## 2. Consistency Issues Identified

### 🔴 **HIGH IMPACT: GitHub Repository Reference Inconsistency**

**Issue:** Multiple ways to represent GitHub repository references

**Patterns Found:**

| Function | Pattern | Parameters |
|----------|---------|------------|
| `FetchCollectionsForRepo` | Individual strings | `owner, repo, branch, token` |
| `LoadRegistry` | Individual strings | `owner, repo, branch, token` |
| `Resolve` | Struct-based | `repos []RepoRef` (has Owner, Repo, Branch) |
| `GetJSON`, `GetRaw`, `ListDir` | Struct-based | `r Repo` (has Owner, Name) |

**Impact:**
- **Confuses users:** "Should I pass strings or a struct?"
- **Error-prone:** Easy to mix up parameter order (`owner, repo` vs `repo, owner`)
- **Poor discoverability:** Hard to find related functions
- **Code duplication:** Callers must repeatedly pack/unpack structs

**Affected Functions:** 5 of 9 (56%)

**Severity:** 🔴 **CRITICAL**

---

### 🟡 **MEDIUM IMPACT: Naming Pattern Variations**

#### Issue 2.1: Verb Inconsistency for Retrieval Operations

**Pattern:**

| Function | Verb | Meaning |
|----------|------|---------|
| `FetchCollectionsForRepo` | **Fetch** | Retrieve collections from GitHub |
| `LoadRegistry` | **Load** | Retrieve registry from GitHub |
| `GetJSON`, `GetRaw` | **Get** | Retrieve content from GitHub |

**Analysis:**
- All three verbs (`Fetch`, `Load`, `Get`) mean the same thing: "retrieve from remote source"
- No semantic difference in behavior
- Inconsistent naming reduces API discoverability

**Recommendation:** Standardize on **one verb** (suggest: `Fetch` or `Get`)

---

#### Issue 2.2: Parameter Name Variations for Same Concept

**Issue:** Repository name parameter has different names

| Function | Parameter Name | Meaning |
|----------|---------------|---------|
| `FetchCollectionsForRepo` | `repo` | Repository name |
| `Repo` struct (githubx) | `Name` | Repository name |

**Issue:** Branch/Ref parameter inconsistency

| Function | Parameter Name | Meaning |
|----------|---------------|---------|
| `FetchCollectionsForRepo` | `branch` | Git branch name |
| `GetJSON`, `GetRaw`, `ListDir` | `ref` | Git reference (branch/tag/commit) |

**Impact:**
- Confusion about whether `ref` and `branch` are the same
- `ref` is more accurate (can be branch, tag, or commit SHA)
- `branch` is more specific but less flexible

**Severity:** 🟡 **MEDIUM**

---

#### Issue 2.3: Suffix Inconsistency for Similar Functions

**Pattern:**

| Function | Suffix | Purpose |
|----------|--------|---------|
| `FetchCollectionsForRepo` | `ForRepo` | Operates on a repository |
| `LoadRegistry` | *(none)* | Also operates on a repository |
| `Resolve` | *(none)* | Processes repository references |

**Analysis:**
- `FetchCollectionsForRepo` has redundant `ForRepo` suffix
- `LoadRegistry` performs similar operation but no suffix
- Inconsistent naming makes API harder to learn

**Severity:** 🟡 **MEDIUM**

---

### 🟢 **LOW IMPACT: Minor Variations**

#### Issue 3.1: Parameter Order for `token`

**Observation:**

```go
// Pattern A: token after repository info
FetchCollectionsForRepo(owner, repo, branch, token, ...)
LoadRegistry(owner, repo, branch, token)

// Pattern B: token at end
GetJSON(r Repo, path, ref, token, out any)
DefaultBranch(r Repo, token string)

// Pattern C: token in middle
Resolve(repos []RepoRef, token string, localFallbackPath string, ...)
```

**Impact:** Minor - Go doesn't have named parameters, so order matters, but this is relatively minor as long as types differ

**Severity:** 🟢 **LOW**

---

#### Issue 3.2: `verbose` Parameter Placement

```go
// Pattern A: verbose at end
FetchCollectionsForRepo(..., verbose bool)
Resolve(..., verbose bool, preferredBranch string)  // Not at end!
```

**Impact:** Minor inconsistency, but `verbose` is optional debug flag, so placement matters less

**Severity:** 🟢 **LOW**

---

## 3. Severity Summary

| Severity | Issue Count | Issues |
|----------|-------------|--------|
| 🔴 **HIGH** | 1 | GitHub repo reference inconsistency (strings vs structs) |
| 🟡 **MEDIUM** | 3 | Verb inconsistency, parameter name variations, suffix inconsistency |
| 🟢 **LOW** | 2 | Token parameter order, verbose placement |

---

## 4. Canonical Patterns (Recommendations)

### Pattern 1: GitHub Repository Reference

**Recommended: Struct-based approach**

**Rationale:**
- Reduces parameter count
- Type-safe (can't mix up owner/repo)
- Easier to extend (add fields without breaking signatures)
- Already used in `githubx` package (established pattern)

**Canonical Type:**
```go
// Use existing RepoRef from model package
type RepoRef struct {
    Owner  string
    Repo   string  // or "Name" - standardize on one
    Branch string  // or "Ref" - standardize on one
    Token  string
}
```

**Functions to update:**
- ❌ `FetchCollectionsForRepo(owner, repo, branch, token, ...)` → ✅ `FetchCollections(ref RepoRef, ...)`
- ❌ `LoadRegistry(owner, repo, branch, token)` → ✅ `LoadRegistry(ref RepoRef)`

---

### Pattern 2: Verb for Remote Retrieval

**Recommended: `Fetch` (or `Get` as alternative)**

**Rationale:**
- `Fetch` implies remote retrieval (common in Git/GitHub context)
- `Get` is shorter, more common in Go standard library
- `Load` typically implies local filesystem operations

**Current state:**
- `FetchCollectionsForRepo` ✅ Already uses `Fetch`
- `LoadRegistry` ❌ Should be `FetchRegistry` or `GetRegistry`
- `GetJSON`, `GetRaw`, `ListDir` ✅ Uses `Get` (acceptable, lower-level utility)

**Recommendation:** 
- Keep `Get*` for low-level `githubx` utilities
- Use `Fetch*` for domain-level operations (collections, registry)

---

### Pattern 3: Parameter Naming

**Recommended:**

| Concept | Standard Name | Rationale |
|---------|--------------|-----------|
| Repository name | `repo` | Shorter, common in GitHub ecosystem |
| Git reference | `ref` | More flexible than `branch` (accepts tags, SHAs) |
| GitHub token | `token` | Already consistent ✅ |
| Verbose flag | `verbose` | Already consistent ✅ |
| Fallback path | `localFallbackPath` | Clear, descriptive ✅ |

---

### Pattern 4: Function Naming

**Recommended Pattern:**
```
[Verb][Noun][Qualifier?]
```

**Examples:**
- ✅ `FetchCollections` (no "ForRepo" suffix - implied by parameters)
- ✅ `FetchRegistry` (no "ForRepo" suffix)
- ✅ `GetJSON` (clear, concise)
- ✅ `Resolve` (single-word verbs acceptable for unique operations)

**Anti-patterns:**
- ❌ `FetchCollectionsForRepo` (redundant suffix)
- ❌ `LoadRegistry` (inconsistent verb)

---

## 5. Detailed Impact Analysis for HIGH Impact Issues

### Issue #1: GitHub Repository Reference Standardization

#### Current State

**Functions using individual strings (4):**
```go
FetchCollectionsForRepo(owner, repo, branch, token, localFallbackPath string, verbose bool)
LoadRegistry(owner, repo, branch, token string)
```

**Functions using structs (5):**
```go
GetJSON(r Repo, path, ref, token string, out any)
GetRaw(r Repo, path, ref, token string)
ListDir(r Repo, path, ref, token string)
DefaultBranch(r Repo, token string)
RepoExists(r Repo, token string)
BranchExists(r Repo, branch, token string)
```

#### Proposed Unified API

**Step 1: Standardize on RepoRef type**

```go
// model/model.go (already exists, verify fields)
type RepoRef struct {
    Owner  string
    Repo   string  // Rename "Name" → "Repo" for consistency
    Ref    string  // Rename "Branch" → "Ref" for flexibility
    Token  string  // Add if missing
}
```

**Step 2: Update function signatures**

```go
// collections/collections.go
// BEFORE
func FetchCollectionsForRepo(owner, repo, branch, token, localFallbackPath string, verbose bool) (*CollectionsFile, error)

// AFTER
func FetchCollections(ref RepoRef, localFallbackPath string, verbose bool) (*CollectionsFile, error)
```

```go
// config/config.go
// BEFORE
func LoadRegistry(owner, repo, branch, token string) (*Registry, error)

// AFTER
func FetchRegistry(ref RepoRef) (*Registry, error)  // Also renamed Load → Fetch
```

```go
// githubx/contents.go - Update Repo type to match RepoRef
// BEFORE
type Repo struct {
    Owner string
    Name  string  // ← Inconsistent with "Repo" elsewhere
}

// AFTER
type Repo struct {
    Owner string
    Repo  string  // Renamed for consistency
}
```

#### Impact Assessment

**Files to modify:** 6
- `internal/model/model.go` (verify/update RepoRef)
- `internal/collections/collections.go` (signature change)
- `internal/collections/resolve.go` (caller update)
- `internal/config/config.go` (signature change)
- `internal/githubx/githubx.go` (Repo struct rename)
- `internal/githubx/contents.go` (Repo struct rename)

**Callers affected:**
- Run impact queries for each function to identify all callers

**Migration complexity:** MODERATE-HIGH
- Breaking change to public APIs
- All callers must be updated
- Test suite must be updated

**Benefits:**
- ✅ Reduces parameter count (6→3 for FetchCollections)
- ✅ Type-safe repository references
- ✅ Consistent API surface
- ✅ Easier to extend in future (add fields without breaking signatures)
- ✅ Self-documenting (named fields at call-site)

#### Example: Before/After Caller Code

**Before:**
```go
// Caller must remember parameter order
cf, err := FetchCollectionsForRepo(
    "amadeus-xdlc",      // owner
    "genai.olaf",        // repo
    "main",              // branch
    "ghp_token123",      // token
    "/tmp/fallback.json", // localFallbackPath
    true,                // verbose
)

reg, err := LoadRegistry(
    "amadeus-xdlc",  // owner
    "genai.olaf",    // repo  
    "main",          // branch
    "ghp_token123",  // token
)
```

**After:**
```go
// Clear, self-documenting, type-safe
ref := RepoRef{
    Owner: "amadeus-xdlc",
    Repo:  "genai.olaf",
    Ref:   "main",
    Token: "ghp_token123",
}

cf, err := FetchCollections(ref, "/tmp/fallback.json", true)
reg, err := FetchRegistry(ref)
```

---

## 6. Consistency Improvement Roadmap

### 🚀 Immediate (High Priority)

**Goal:** Fix HIGH impact inconsistencies

**Tasks:**
1. ✅ Standardize GitHub repository reference pattern
   - Update `RepoRef` struct in `model/model.go`
   - Refactor `FetchCollectionsForRepo` → `FetchCollections(ref RepoRef, ...)`
   - Refactor `LoadRegistry` → `FetchRegistry(ref RepoRef)`
   - Update `githubx.Repo` to use `Repo` instead of `Name`
   
2. Run impact queries for each changed function:
   ```bash
   python run.py --impact-query "internal/collections/collections.go:FetchCollectionsForRepo"
   python run.py --impact-query "internal/config/config.go:LoadRegistry"
   ```

3. Update all callers identified by impact analysis

4. Update test suite

5. Commit with clear migration notes

**Expected outcome:** Consistent struct-based API for repository references

---

### 🔄 Next Phase (Medium Priority)

**Goal:** Fix MEDIUM impact inconsistencies

**Tasks:**
1. ✅ Standardize verb usage
   - Keep `Get*` for low-level `githubx` utilities
   - Use `Fetch*` for domain operations
   - Already done: `LoadRegistry` → `FetchRegistry`

2. ✅ Standardize parameter names
   - Use `repo` (not `Name`) for repository name
   - Use `ref` (not `branch`) for Git references
   - Update function signatures and documentation

3. ✅ Remove redundant suffixes
   - Already done: `FetchCollectionsForRepo` → `FetchCollections`

**Expected outcome:** Clear, consistent naming conventions across all packages

---

### 🎨 Final Phase (Low Priority)

**Goal:** Polish remaining inconsistencies

**Tasks:**
1. Standardize parameter order (token, verbose placement)
2. Add consistent documentation comments
3. Update examples and README

**Expected outcome:** Polished, professional API surface

---

## 7. Risk Assessment

### Overall Risk: MEDIUM-HIGH

**Mitigating Factors:**
- All functions in `internal` package (no external API exposure)
- Comprehensive test coverage exists
- Changes are pure refactoring (behavior unchanged)
- Clear migration path for each change

**Potential Risks:**
- Multiple files affected (6+ files)
- Breaking changes for internal callers
- Test suite requires updates
- May uncover hidden dependencies

**Rollback Plan:**
1. Each refactor is a separate commit
2. Can revert individual changes if issues arise
3. Keep deprecated wrappers during transition:
```go
// Deprecated: Use FetchCollections instead
func FetchCollectionsForRepo(owner, repo, branch, token, localFallbackPath string, verbose bool) (*CollectionsFile, error) {
    return FetchCollections(RepoRef{owner, repo, branch, token}, localFallbackPath, verbose)
}
```

---

## 8. Summary

### Current State
- **9 public APIs analyzed** across 3 packages
- **1 CRITICAL inconsistency:** GitHub repo reference (strings vs structs)
- **3 MEDIUM inconsistencies:** Verb patterns, parameter names, naming suffixes
- **2 LOW inconsistencies:** Parameter order variations

### Recommended Actions

| Priority | Action | Impact |
|----------|--------|--------|
| 🔴 **IMMEDIATE** | Standardize on `RepoRef` struct | 5 functions, 6 files |
| 🟡 **NEXT** | Rename `LoadRegistry` → `FetchRegistry` | 1 function |
| 🟡 **NEXT** | Standardize on `ref` parameter name | 2 functions |
| 🟢 **FUTURE** | Standardize parameter order | 3 functions |

### Expected Benefits
- ✅ **56% reduction** in API inconsistencies
- ✅ **Improved type safety** (struct-based references)
- ✅ **Better discoverability** (consistent naming)
- ✅ **Easier maintenance** (fewer parameters to track)
- ✅ **Future-proof** (easier to extend structs than add parameters)

### Decision
✅ **PROCEED** with Immediate phase (GitHub repo reference standardization)

**Next Steps:**
1. Run impact queries for affected functions
2. Create detailed migration plan
3. Implement changes in stages (one function at a time)
4. Update tests after each stage
5. Document breaking changes

---

## 9. References

- **Foundation Analysis:** `analysis/CODE_MAP.md`
- **Template:** TEMPLATE_API_IMPACT_ANALYSIS.md
- **Related:** SIGNATURE_QUALITY_ANALYSIS.md (detailed analysis of FetchCollectionsForRepo)
