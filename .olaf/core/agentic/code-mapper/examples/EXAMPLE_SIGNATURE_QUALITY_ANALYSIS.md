# Signature Quality Analysis

**Analysis Date:** December 1, 2025  
**Target Module:** internal/collections  
**Analyzed Function:** `FetchCollectionsForRepo`

---

## 1. Current Signature Analysis

### Function Signature
```go
func FetchCollectionsForRepo(owner, repo, branch, token, localFallbackPath string, verbose bool) (*CollectionsFile, error)
```

**Location:** `internal/collections/collections.go:33`

---

## 2. Signature Quality Evaluation

### ✅ **Parameter Names: CLEAR (8/10)**

| Parameter | Clarity | Assessment |
|-----------|---------|------------|
| `owner` | ✅ Clear | GitHub repository owner name |
| `repo` | ✅ Clear | GitHub repository name |
| `branch` | ✅ Clear | Git branch name |
| `token` | ✅ Clear | GitHub API authentication token |
| `localFallbackPath` | ✅ Clear | Filesystem path for offline fallback |
| `verbose` | ✅ Clear | Boolean flag for debug logging |

**Analysis:** All parameter names are descriptive and follow Go conventions.

### ⚠️ **Function Name: ACCEPTABLE (7/10)**

**Current:** `FetchCollectionsForRepo`

**Issues:**
- **Redundant suffix**: "ForRepo" is implied by the first two parameters (`owner`, `repo`)
- **Not action-focused**: Could be more concise

**Strength:**
- Clearly indicates it fetches collections
- Follows Go naming conventions

### ⚠️ **Parameter Count: BORDERLINE (6 parameters)**

**Current Count:** 6 parameters (5 string + 1 bool)

**Assessment:**
- Acceptable: ≤ 4 parameters ✅
- Borderline: 5-6 parameters ⚠️  **← Current state**
- Code smell: > 6 parameters ❌

**Impact:** 
- Function is becoming difficult to call without IDE assistance
- High cognitive load to remember parameter order
- All parameters are required (no optionals), which is good
- Similar functions might duplicate this pattern (DRY violation risk)

### ✅ **Parameter Types: GOOD**

**Positive:**
- No primitive obsession (GitHub reference uses separate strings, which is common Go pattern)
- `verbose` boolean is acceptable (single behavioral toggle for logging)
- No multiple boolean flags (no SRP violation)

**Consideration:**
- Could potentially introduce `type GitHubRepo struct { Owner, Name, Branch string }` for consistency

### ✅ **Return Type: CLEAR**

```go
(*CollectionsFile, error)
```

**Assessment:**
- Idiomatic Go error handling
- Pointer return allows nil check
- Clear what's being returned

### ⚠️ **Consistency: MODERATE**

**Codebase Pattern Check:**
- Need to verify if other functions use similar patterns
- Parameter order consistency: `owner, repo, branch` appears standard

---

## 3. Issues Identified

### Issue #1: Function Name Redundancy (Priority: LOW)
**Current:** `FetchCollectionsForRepo(owner, repo, ...)`  
**Observation:** "ForRepo" suffix is redundant when `owner` and `repo` parameters already specify the repository

**Impact:** Minor clarity issue, slightly verbose

### Issue #2: Parameter Count (Priority: MEDIUM)
**Current:** 6 parameters  
**Observation:** Borderline high parameter count

**Impact:** 
- Reduces function usability
- Increases caller complexity
- Makes refactoring more difficult

---

## 4. Impact Analysis

### Callers Identified (2 total)

**Production Caller (1):**
```
internal/collections/resolve.go → Resolve()
```

**Test Caller (1):**
```
internal/collections/collections_test.go → TestFetchCollectionsForRepo_*
```

### Usage Context

From `internal/collections/resolve.go:Resolve()`:
```go
// Retry loop with backoff
for attempt := 0; attempt <= maxRetries; attempt++ {
    cf, err := FetchCollectionsForRepo(
        ref.Owner,
        ref.Repo,
        actualBranch,
        token,
        localFallbackPath,
        verbose,
    )
    if err == nil {
        merged[col.ID] = col
        sources[col.ID] = ref
        break
    }
    // ... retry logic
}
```

**Observation:** Caller already has repository information in a `RepoRef` struct but must unpack it into individual parameters.

---

## 5. Proposed Improvements

### Option A: Simplify Name (MINIMAL CHANGE)

**Proposed Signature:**
```go
func FetchCollections(owner, repo, branch, token, localFallbackPath string, verbose bool) (*CollectionsFile, error)
```

**Rationale:**
- Remove redundant "ForRepo" suffix
- Parameters already make it clear it's for a repository
- More concise, equally clear

**Impact:**
- **Callers affected:** 2 (1 production, 1 test)
- **Risk:** LOW (simple rename)
- **Migration:** Find-replace in 2 files

---

### Option B: Introduce Options Struct (RECOMMENDED)

**Proposed Signature:**
```go
type FetchOptions struct {
    Owner             string
    Repo              string
    Branch            string
    Token             string
    LocalFallbackPath string
    Verbose           bool
}

func FetchCollections(opts FetchOptions) (*CollectionsFile, error)
```

**Rationale:**
- Reduces parameter count from 6 → 1
- Named fields improve call-site readability
- Easier to add optional parameters in future
- Allows partial initialization with defaults

**Impact:**
- **Callers affected:** 2 (1 production, 1 test)
- **Risk:** MEDIUM (structural change)
- **Migration complexity:** Moderate (requires caller restructuring)

**Before (caller in resolve.go):**
```go
cf, err := FetchCollectionsForRepo(
    ref.Owner,
    ref.Repo,
    actualBranch,
    token,
    localFallbackPath,
    verbose,
)
```

**After (with Options struct):**
```go
cf, err := FetchCollections(FetchOptions{
    Owner:             ref.Owner,
    Repo:              ref.Repo,
    Branch:            actualBranch,
    Token:             token,
    LocalFallbackPath: localFallbackPath,
    Verbose:           verbose,
})
```

**Benefit at call-site:** Explicit field names prevent parameter order mistakes

---

### Option C: Use Existing RepoRef Struct (MOST CONSISTENT)

**Observation:** `internal/collections/resolve.go` already defines:
```go
type RepoRef struct {
    Owner  string
    Repo   string
    Branch string
    Token  string
}
```

**Proposed Signature:**
```go
func FetchCollections(ref RepoRef, localFallbackPath string, verbose bool) (*CollectionsFile, error)
```

**Rationale:**
- Reduces parameters from 6 → 3
- Reuses existing type (no new types needed)
- Caller in `resolve.go` already has `RepoRef` available
- Consistent with existing domain model

**Impact:**
- **Callers affected:** 2 (1 production, 1 test)
- **Risk:** MEDIUM (signature change)
- **Migration complexity:** Low (caller already has RepoRef)

**Before (caller in resolve.go):**
```go
cf, err := FetchCollectionsForRepo(
    ref.Owner,
    ref.Repo,
    actualBranch,
    token,
    localFallbackPath,
    verbose,
)
```

**After (with RepoRef):**
```go
// Update ref.Branch if needed
workingRef := ref
workingRef.Branch = actualBranch

cf, err := FetchCollections(workingRef, localFallbackPath, verbose)
```

**Considerations:**
- Need to check if `RepoRef` includes `Token` field (may need to add it)
- More idiomatic Go (passing structs vs many primitives)

---

## 6. Recommended Action: Option C (Use RepoRef)

### Rationale
1. **Leverages existing type:** No new types needed
2. **Best parameter reduction:** 6 → 3 parameters
3. **Aligns with domain model:** RepoRef represents GitHub repository reference
4. **Minimal caller impact:** Primary caller already has RepoRef
5. **Future-proof:** Easy to extend RepoRef without changing function signature

### Implementation Steps

**Step 1: Verify/Update RepoRef**
```go
// Check if RepoRef in resolve.go includes Token
type RepoRef struct {
    Owner  string
    Repo   string
    Branch string
    Token  string  // ← Ensure this exists
}
```

**Step 2: Update Function Signature**
```go
// collections.go:33
func FetchCollections(ref RepoRef, localFallbackPath string, verbose bool) (*CollectionsFile, error) {
    // Update internal references:
    // ref.Owner instead of owner
    // ref.Repo instead of repo
    // ref.Branch instead of branch
    // ref.Token instead of token
}
```

**Step 3: Update Caller in resolve.go**
```go
// Before (Lines ~40-50)
cf, err := FetchCollectionsForRepo(
    ref.Owner,
    ref.Repo,
    actualBranch,
    token,
    localFallbackPath,
    verbose,
)

// After
workingRef := ref
workingRef.Branch = actualBranch
cf, err := FetchCollections(workingRef, localFallbackPath, verbose)
```

**Step 4: Update Tests**
```go
// collections_test.go - Update all test calls
cf, err := FetchCollections(
    RepoRef{
        Owner:  "test-owner",
        Repo:   "test-repo",
        Branch: "main",
        Token:  "",
    },
    "/tmp/fallback.json",
    false,
)
```

### Migration Complexity: MODERATE

**Files to Modify:** 3
- `internal/collections/collections.go` (function implementation)
- `internal/collections/resolve.go` (production caller)
- `internal/collections/collections_test.go` (test caller)

**Breaking Change:** YES
- This is a public function in the internal package
- No external callers (internal package)
- Safe to refactor

**Testing Requirements:**
- ✅ Existing tests already cover the function behavior
- Update test calls to use new signature
- Run full test suite: `go test ./internal/collections/...`

---

## 7. Risk Assessment

### Change Risk: LOW-MEDIUM

**Mitigating Factors:**
- Function is in `internal` package (no external API exposure)
- Only 2 callers (both under our control)
- Comprehensive test coverage exists
- Behavior unchanged (pure signature refactor)

**Potential Risks:**
- Need to verify `RepoRef` includes `Token` field
- May impact future external callers if package is exposed

### Rollback Plan

**If issues arise:**
1. Revert commit (signature change is isolated)
2. Keep old function as deprecated wrapper:
```go
// Deprecated: Use FetchCollections instead
func FetchCollectionsForRepo(owner, repo, branch, token, localFallbackPath string, verbose bool) (*CollectionsFile, error) {
    return FetchCollections(RepoRef{owner, repo, branch, token}, localFallbackPath, verbose)
}
```

---

## 8. Summary

### Current State
- **Function:** `FetchCollectionsForRepo` with 6 parameters
- **Issues:** Borderline high parameter count, redundant name suffix
- **Callers:** 2 (low impact)

### Recommended Improvement
- **Change:** Use existing `RepoRef` struct to reduce parameters to 3
- **Rename:** `FetchCollectionsForRepo` → `FetchCollections`
- **Impact:** 2 callers, 3 files modified
- **Risk:** LOW-MEDIUM (internal package, well-tested)

### Decision
✅ **PROCEED** with Option C (RepoRef approach)

**Next Steps:**
1. Verify `RepoRef` structure includes all needed fields
2. Implement signature change
3. Update callers
4. Run test suite
5. Commit with clear migration notes

---

## 9. References

- **Impact Analysis Source:** `python run.py --impact-query "internal/collections/collections.go:FetchCollectionsForRepo"`
- **Context Source:** `python run.py --contextual-read "internal/collections/collections.go:FetchCollectionsForRepo" --show-related-code`
- **Template:** TEMPLATE_API_IMPACT_ANALYSIS.md
