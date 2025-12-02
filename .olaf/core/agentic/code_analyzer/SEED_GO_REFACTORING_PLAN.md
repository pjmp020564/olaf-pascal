# Refactoring Plan for `seed.go`

## 📊 Initial Metrics (Why Refactor?)

| Metric | Value | Status |
|--------|-------|--------|
| Lines of Code | 359 | ⚠️ Large |
| Functions | 7 | ✅ Reasonable |
| Cyclomatic Complexity | 85 | 🔴 **CRITICAL** (threshold: 25) |
| Halstead Difficulty | 55.55 | 🔴 Very hard to understand |
| Has Tests | ❌ No | 🔴 High risk |
| Git Modifications (6mo) | 3 | ⚠️ Active |
| Refactoring Priority | CRITICAL | 🔴 **Top candidate** |

**Impact Score: 82.22/100** - Highest priority for refactoring

---

## 🔍 Current Structure

### Functions (Line Numbers):
1. **ResolveSeed** (L32) - 118 lines - **PUBLIC API / ORCHESTRATOR**
2. **SaveSeed** (L150) - 17 lines - File I/O
3. **ensureGlobalSeed** (L167) - 14 lines - Setup helper
4. **loadSeedFile** (L181) - 49 lines - File I/O
5. **promptForSeed** (L230) - 42 lines - User interaction
6. **validateSeed** (L272) - 47 lines - External validation (GitHub API)
7. **detectCurrentGitRepo** (L319) - 40 lines - Git detection

### Current Responsibilities (Mixed):
- ❌ Configuration resolution (orchestration)
- ❌ File I/O operations
- ❌ User prompting/interaction
- ❌ External validation (GitHub API)
- ❌ Git repository detection
- ❌ Global config management

**Problem:** Single file handles 6 different responsibilities!

---

## ❌ Python's Initial Plan (REJECTED)

```
Group 1: other_operations
  - ResolveSeed (coupling: 6)

Group 2: internal_helpers  
  - ensureGlobalSeed, loadSeedFile, promptForSeed, validateSeed, detectCurrentGitRepo
  (coupling: 6)
```

### Why This Plan is BAD:

1. **Meaningless names** - "other_operations", "internal_helpers" say nothing about purpose
2. **Breaks the orchestrator** - ResolveSeed is the public API, isolating it breaks everything
3. **High coupling (6) on both** - Extraction will cause import cycles and breakage
4. **Ignores semantic relationships** - Functions grouped by name prefix, not by what they DO

---

## ✅ LLM-Revised Plan (APPROVED)

### Strategy: **Extract by Responsibility, Keep Orchestrator**

The key insight: **ResolveSeed is an orchestrator** - it calls all other functions in a specific workflow:

```
ResolveSeed workflow:
1. Try local .olaf/olaf-config.json → loadSeedFile()
2. Try global ~/.olaf-global/olaf-config.json → loadSeedFile()
3. Try git detection → detectCurrentGitRepo()
4. Validate against GitHub → validateSeed()
5. Prompt user if allowed → promptForSeed()
6. Save if needed → SaveSeed()
```

### New File Structure:

```
internal/config/
├── seed.go                    (KEEP - orchestrator + public API)
│   └── ResolveSeed()          [118 lines] - Main entry point
│   └── ensureGlobalSeed()     [14 lines] - Setup helper (stays with orchestrator)
│
├── seed_io.go                 (NEW - File operations)
│   └── loadSeedFile()         [49 lines] - Read config from disk
│   └── SaveSeed()             [17 lines] - Write config to disk
│   └── Total: ~66 lines
│
├── seed_validation.go         (NEW - External validation)
│   └── validateSeed()         [47 lines] - GitHub API verification
│   └── Total: ~47 lines
│
├── seed_prompt.go             (NEW - User interaction)
│   └── promptForSeed()        [42 lines] - Interactive prompting
│   └── Total: ~42 lines
│
└── seed_git.go                (NEW - Git operations)
    └── detectCurrentGitRepo() [40 lines] - Git remote detection
    └── Total: ~40 lines
```

### Extraction Order (Low → High Coupling):

1. **🟢 seed_git.go** (coupling: 0)
   - `detectCurrentGitRepo()` - No internal dependencies
   - Only uses: `os/exec`, `strings`
   - **Safe to extract first**

2. **🟢 seed_validation.go** (coupling: 0)
   - `validateSeed()` - No internal dependencies
   - Only uses: GitHub API (external)
   - **Safe to extract second**

3. **🟡 seed_io.go** (coupling: 1)
   - `loadSeedFile()`, `SaveSeed()` - Only depend on each other
   - Low internal coupling
   - **Extract third**

4. **🟡 seed_prompt.go** (coupling: 2)
   - `promptForSeed()` - Calls `validateSeed()` (now imported)
   - Medium coupling
   - **Extract fourth**

5. **✅ seed.go** (KEEP)
   - `ResolveSeed()` - Orchestrates all above functions
   - `ensureGlobalSeed()` - Helper for global config setup
   - Now imports: seed_io, seed_validation, seed_prompt, seed_git
   - **Stays as coordinator**

---

## 🔧 Step-by-Step Extraction

### Phase 1: Preparation (LLM)

#### 1.1 Create Characterization Tests
```go
// seed_test.go
func TestResolveSeedWorkflow(t *testing.T) {
    // Capture EXACT current behavior:
    // - Priority order: local → global → git → prompt → defaults
    // - File locations tried
    // - Error handling
    // - GitHub API calls
}

func TestLoadSeedFile_ValidConfig(t *testing.T) { ... }
func TestLoadSeedFile_InvalidJSON(t *testing.T) { ... }
func TestSaveSeed_CreatesDirectory(t *testing.T) { ... }
func TestValidateSeed_GitHubAPI(t *testing.T) { ... }
func TestPromptForSeed_UserInput(t *testing.T) { ... }
func TestDetectCurrentGitRepo_GitRemote(t *testing.T) { ... }
```

**Why?** These tests lock in current behavior. After refactoring, ALL must still pass.

#### 1.2 Create Interfaces (Dependency Injection)
```go
// seed_interfaces.go
type FileSystemOps interface {
    ReadFile(path string) ([]byte, error)
    WriteFile(path string, data []byte) error
    MkdirAll(path string) error
}

type GitOps interface {
    GetRemoteURL() (string, error)
}

type UserPrompt interface {
    ReadLine(prompt string) (string, error)
}

type GitHubValidator interface {
    ValidateRepo(org, repo, branch, token string) (string, bool, error)
}
```

**Why?** Makes extracted code testable without real file I/O, git, or user input.

#### 1.3 Run Baseline
```bash
go build ./internal/config
go test ./internal/config
# MUST PASS before refactoring starts
```

---

### Phase 2: Extraction (Python Script)

#### 2.1 Extract `seed_git.go`
```bash
# Python script does:
1. Copy detectCurrentGitRepo() to seed_git.go
2. Add package config header
3. Add necessary imports (os/exec, strings, model)
4. Remove from seed.go
5. Add to seed.go: import for detectCurrentGitRepo
```

**Validate:**
```bash
go build ./internal/config  # Must succeed
go test ./internal/config   # All tests pass
```

#### 2.2 Extract `seed_validation.go`
```bash
# Python script extracts validateSeed()
# Similar process as 2.1
```

#### 2.3 Extract `seed_io.go`
```bash
# Python script extracts loadSeedFile() and SaveSeed()
```

#### 2.4 Extract `seed_prompt.go`
```bash
# Python script extracts promptForSeed()
# Update import: validateSeed now comes from seed_validation
```

---

### Phase 3: Validation (LLM Fixes)

#### 3.1 Build Validation
```bash
go build ./internal/config
```

**Expected Issues (LLM fixes):**
- ❌ Missing imports in extracted files
- ❌ Import cycles (if any)
- ❌ Visibility issues (lowercase functions now in different files)

**LLM Action:**
- Fix import statements
- Make functions public (capitalize) if needed across files
- Resolve import cycles by adjusting structure

#### 3.2 Test Validation
```bash
go test ./internal/config
```

**Critical Check:**
```
Baseline: 48/48 tests passed
After:    48/48 tests passed ✅
```

**If tests fail, LLM:**
- Analyzes test failures
- Identifies breaking changes
- Fixes function signatures/imports
- Re-runs tests

---

## 📊 Expected Results

### Before Refactoring:
```
seed.go: 359 lines, 7 functions, complexity 85
├── Mixed responsibilities
├── Hard to test (no tests)
├── Halstead difficulty: 55.55
└── Single point of failure
```

### After Refactoring:
```
seed.go: ~150 lines, 2 functions, complexity ~30
├── ResolveSeed() - orchestrator only
└── ensureGlobalSeed() - helper

seed_io.go: ~66 lines, 2 functions, complexity ~15
├── loadSeedFile()
└── SaveSeed()

seed_validation.go: ~47 lines, 1 function, complexity ~10
└── validateSeed()

seed_prompt.go: ~42 lines, 1 function, complexity ~8
└── promptForSeed()

seed_git.go: ~40 lines, 1 function, complexity ~12
└── detectCurrentGitRepo()

Total: ~345 lines (same code, better organized)
```

### Benefits:
- ✅ **Single Responsibility**: Each file has one clear purpose
- ✅ **Testability**: Each function easier to test in isolation
- ✅ **Maintainability**: Changes to git detection don't affect file I/O
- ✅ **Readability**: Developers quickly find where file operations happen
- ✅ **Lower Complexity**: Each file has complexity < 25
- ✅ **Reusability**: seed_io, seed_validation can be used by other modules

---

## 🎯 Success Criteria

- ✅ All characterization tests pass
- ✅ Build succeeds without errors
- ✅ No test degradation (48/48 → 48/48)
- ✅ Code coverage maintained or improved
- ✅ No import cycles
- ✅ Each extracted file has complexity < 25
- ✅ Documentation generated explaining new structure

---

## 🚨 Risks & Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Import cycles | 🔴 High | LLM validates dependency graph before extraction |
| Breaking public API | 🔴 High | ResolveSeed stays in seed.go, preserves interface |
| Test failures | 🟡 Medium | Characterization tests catch regressions |
| Missed dependencies | 🟡 Medium | Python extracts ALL imports, LLM validates |
| File I/O mocking | 🟢 Low | Interfaces created in prep phase |

---

## 📝 Documentation to Generate

### `docs/refactoring/seed_refactoring.md`
```markdown
# Seed Configuration Refactoring

## Why?
- Original seed.go: 359 lines, complexity 85 (CRITICAL)
- Mixed 6 responsibilities in one file
- No unit tests

## What Changed?
- Extracted to 5 files by responsibility
- Each file: single purpose, <100 lines
- Maintained public API (ResolveSeed)
- Added characterization tests

## Migration Guide
No changes required for consumers!
ResolveSeed() still in internal/config/seed.go

## Internal Changes
If you're modifying seed logic:
- File I/O: see seed_io.go
- GitHub validation: see seed_validation.go
- User prompts: see seed_prompt.go
- Git detection: see seed_git.go
- Orchestration: see seed.go (ResolveSeed)
```

---

## 🎬 Execution Command

```bash
python auto_refactor.py /path/to/genai.olaf \
  --target-file .olaf/core/scripts/olaf/internal/config/seed.go \
  --auto-approve \
  --verbose
```

This plan addresses all issues from Python's initial grouping and creates a maintainable, testable structure!
