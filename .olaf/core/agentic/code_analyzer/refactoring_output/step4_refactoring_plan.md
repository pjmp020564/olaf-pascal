# Refactoring Plan: C:\Users\ppaccaud\coderepos\genai.olaf\.olaf\core\scripts\olaf\internal\config\seed.go

# Refactoring Plan for `seed.go`

## 1. Current State Analysis

**File Metrics:**
- **Total Lines:** 360
- **Total Functions:** 7 (2 public, 5 internal)
- **Complexity Hotspots:**
  - `ResolveSeed`: 119 lines, cyclomatic complexity 41, Halstead difficulty 731.4 (extremely high)
  - `loadSeedFile`: 50 lines, cyclomatic complexity 13, Halstead difficulty 107.25
  - `detectCurrentGitRepo`: 42 lines, cyclomatic complexity 10, Halstead difficulty 72.96
  - `validateSeed`: 48 lines, cyclomatic complexity 11, Halstead difficulty 55.76

**Main Responsibilities:**
1. **Orchestration** - Resolving and saving seed configurations
2. **File I/O** - Loading and saving seed files
3. **Git Operations** - Detecting current repository context
4. **User Interaction** - Prompting for seed input
5. **Validation** - Validating seed structure and content

The file is doing too much. The `ResolveSeed` function is a God function (731.4 Halstead difficulty!) that orchestrates everything, making it hard to understand and maintain.

## 2. Semantic Grouping

### Group A: **File I/O Operations**
**Functions:**
- `loadSeedFile` (private, 50 lines)
- `SaveSeed` (public, 18 lines)
- `ensureGlobalSeed` (private, 15 lines)

**Rationale:** These functions handle all file system operations related to seed persistence - reading, writing, and ensuring the global seed file exists.

### Group B: **Git Repository Detection**
**Functions:**
- `detectCurrentGitRepo` (private, 42 lines)

**Rationale:** Isolated responsibility for Git operations. Uses `os/exec` to run git commands and detect repository context.

### Group C: **User Interaction & Validation**
**Functions:**
- `promptForSeed` (private, 43 lines)
- `validateSeed` (private, 48 lines)

**Rationale:** These functions work together to handle user input flow - prompting for seed values and validating them. `promptForSeed` calls `validateSeed`, forming a tight cohesive unit.

### Group D: **Orchestration (stays in original file)**
**Functions:**
- `ResolveSeed` (public, 119 lines)

**Rationale:** This is the main entry point that coordinates all other operations. Should remain in `seed.go` as the primary public API.

## 3. Proposed File Structure

```
config/
��� seed.go              (Orchestration - ResolveSeed)
��� seed_io.go           (File I/O operations)
��� seed_git.go          (Git repository detection)
��� seed_prompt.go       (User interaction & validation)
```

### `seed.go` (Original file - reduced)
**Contains:** `ResolveSeed`
**Purpose:** Main orchestrator and public API entry point
**Lines:** ~120 (down from 360)

### `seed_io.go` (New file)
**Contains:** `loadSeedFile`, `SaveSeed`, `ensureGlobalSeed`
**Purpose:** Handle all seed file persistence operations
**Naming Rationale:** `_io` suffix clearly indicates I/O responsibility; stays in same package
**Estimated Lines:** ~85

### `seed_git.go` (New file)
**Contains:** `detectCurrentGitRepo`
**Purpose:** Git repository context detection
**Naming Rationale:** `_git` suffix indicates Git-specific operations
**Estimated Lines:** ~45

### `seed_prompt.go` (New file)
**Contains:** `promptForSeed`, `validateSeed`
**Purpose:** User interaction and input validation
**Naming Rationale:** `_prompt` suffix indicates user-facing interaction
**Estimated Lines:** ~95

## 4. Extraction Order

### **Level 0: No Internal Dependencies** (Extract First - Lowest Risk)
1. **`detectCurrentGitRepo`**  `seed_git.go`
   - Only called by `ResolveSeed`
   - No dependencies on other internal functions
   - Self-contained Git operations
   - **Risk: LOW**

2. **`validateSeed`**  `seed_prompt.go`
   - Only called by `promptForSeed` and `ResolveSeed`
   - No dependencies on other internal functions
   - Pure validation logic
   - **Risk: LOW**

### **Level 1: Depends on Level 0**
3. **`promptForSeed`**  `seed_prompt.go`
   - Depends on: `validateSeed` (Level 0)
   - Called only by `ResolveSeed`
   - **Risk: LOW-MEDIUM** (calls validateSeed which must be extracted first)

4. **`ensureGlobalSeed`**  `seed_io.go`
   - Depends on: `SaveSeed` (Level 1, but can extract together)
   - Called by `ResolveSeed` and internally
   - **Risk: LOW**

5. **`SaveSeed`**  `seed_io.go`
   - No internal dependencies (but is a public API!)
   - Called by `ResolveSeed` and `ensureGlobalSeed`
   - **Risk: MEDIUM** (public API - external callers may exist)

### **Level 2: Depends on Level 1**
6. **`loadSeedFile`**  `seed_io.go`
   - Called only by `ResolveSeed`
   - Complex function (107.25 Halstead difficulty)
   - **Risk: MEDIUM** (complexity, but isolated)

### **Level 3: Orchestrator** (Stays in place, updated last)
7. **`ResolveSeed`**  remains in `seed.go`
   - Depends on: ALL functions
   - **Risk: HIGH** (731.4 Halstead difficulty, many dependencies)
   - Update imports after all extractions

## 5. Dependencies and Imports

### `seed_io.go` Imports
```go
import (
    "encoding/json"
    "fmt"
    "os"
    "path/filepath"
    
    "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
    "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/util"
)
```

### `seed_git.go` Imports
```go
import (
    "bytes"
    "fmt"
    "os"
    "os/exec"
    "path/filepath"
    "strings"
    
    "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/githubx"
    "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
    "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/util"
)
```

### `seed_prompt.go` Imports
```go
import (
    "bufio"
    "errors"
    "fmt"
    "os"
    "strings"
    
    "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
)
```

### `seed.go` (Updated) Imports
```go
import (
    "fmt"
    "os"
    "path/filepath"
    
    "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
    "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/util"
)
```

**Import Cycle Risk:** ? **NONE** - All new files are in the same package (`config`), so they can call each other freely without import cycles.

## 6. Risk Assessment

### **High Risk Functions:**
1. **`ResolveSeed`** (stays in place)
   - Complexity: 731.4 Halstead difficulty (CRITICAL)
   - Lines: 119
   - Calls: All other functions
   - **Mitigation:** Extract everything else first, then update only the import references

2. **`SaveSeed`** (public API)
   - Risk: External callers may exist
   - **Mitigation:** Keep function signature identical; search codebase for callers before extraction

### **Medium Risk Functions:**
3. **`loadSeedFile`**
   - Complexity: 107.25 Halstead difficulty
   - Lines: 50
   - **Mitigation:** Thorough unit testing after extraction

4. **`promptForSeed`**
   - Depends on `validateSeed`
   - User-facing (harder to test)
   - **Mitigation:** Extract `validateSeed` first

### **Low Risk Functions:**
5. **`detectCurrentGitRepo`** - Self-contained, single caller
6. **`validateSeed`** - Pure function, easy to test
7. **`ensureGlobalSeed`** - Simple, clear purpose

### **Recommended Extraction Order (by risk):**
1. ? Start: `detectCurrentGitRepo`, `validateSeed` (lowest risk)
2. ? Next: `promptForSeed`, `ensureGlobalSeed`, `SaveSeed`
3. ? Then: `loadSeedFile`
4. ? Finally: Update `ResolveSeed` imports only

## 7. Testing Strategy

### **Before Extraction - Characterization Tests**
Create integration tests for the entire `ResolveSeed` flow:
- Test with existing seed file
- Test with missing seed file (prompting flow)
- Test with invalid seed data
- Test Git repo detection scenarios
- Test global seed fallback

**Why:** Establish baseline behavior to verify nothing breaks during refactoring.

### **After Each Extraction - Unit Tests**

**`seed_git.go`:**
- ? Test `detectCurrentGitRepo` with valid repo
- ? Test with no Git repo
- ? Test with Git errors

**`seed_prompt.go`:**
- ? Test `validateSeed` with valid/invalid seeds
- ? Test `promptForSeed` validation flow (mock user input)

**`seed_io.go`:**
- ? Test `loadSeedFile` with existing/missing files
- ? Test `SaveSeed` creates correct JSON
- ? Test `ensureGlobalSeed` creates global seed

### **Final Verification**
- ? Re-run characterization tests
- ? Verify public API (`ResolveSeed`, `SaveSeed`) still works identically
- ? Check for unused imports in all files
- ? Run `gofmt` and linters

### **Critical Test Paths:**
1. **Happy Path:** Valid seed file exists  loads successfully
2. **Prompting Flow:** No seed file  prompt user  validate  save
3. **Git Integration:** Detect repo  populate seed fields
4. **Error Handling:** Invalid JSON, file permission errors, Git command failures

---

## Summary

This refactoring will reduce the main `seed.go` file from 360 lines to ~120 lines, separating concerns into focused modules. The extraction is low-risk because all files remain in the same package, avoiding import cycles. Start with the independent functions (`detectCurrentGitRepo`, `validateSeed`) and work up to the orchestrator (`ResolveSeed`) last.

**Estimated effort:** 2-4 hours with proper testing.