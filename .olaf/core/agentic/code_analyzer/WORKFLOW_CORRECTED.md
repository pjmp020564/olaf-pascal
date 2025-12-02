# Auto-Refactoring Workflow - CORRECTED

## Key Insight: Python Extracts Facts, LLM Makes Decisions

### Step 3: Extract Code Structure (Python - Facts Only) ✅

**Plugin**: `code-structure-extractor`

**What Python CAN do** (mechanical extraction):
- ✅ Extract function names, line numbers, sizes
- ✅ Build call graph (who calls who)
- ✅ List imports and categorize them
- ✅ Calculate complexity metrics (cyclomatic, Halstead)
- ✅ Identify public vs internal functions

**What Python CANNOT do** (requires semantic understanding):
- ❌ Understand what functions do
- ❌ Group by responsibility
- ❌ Determine extraction order
- ❌ Make refactoring recommendations

**Output**: `step3_code_structure.json`
```json
{
  "file": "seed.go",
  "language": "go",
  "total_lines": 359,
  "total_functions": 7,
  "functions": [
    {
      "name": "ResolveSeed",
      "line_start": 32,
      "line_end": 149,
      "line_count": 118,
      "is_public": true,
      "complexity": {
        "cyclomatic": 15,
        "halstead_difficulty": 95.3
      }
    },
    {
      "name": "validateSeed",
      "line_start": 272,
      "line_end": 318,
      "line_count": 47,
      "is_public": false,
      "complexity": {
        "cyclomatic": 8,
        "halstead_difficulty": 34.2
      }
    }
  ],
  "call_graph": {
    "ResolveSeed": ["loadSeedFile", "validateSeed", "promptForSeed", "SaveSeed"],
    "validateSeed": [],
    "detectCurrentGitRepo": [],
    "loadSeedFile": [],
    "promptForSeed": ["detectCurrentGitRepo", "validateSeed"],
    "SaveSeed": []
  },
  "imports": {
    "total": 12,
    "stdlib": ["encoding/json", "os", "path/filepath"],
    "external": ["github.com/olafhq/olaf/githubx"],
    "internal": ["./model", "./util"]
  },
  "public_api": ["ResolveSeed", "SaveSeed"],
  "internal_helpers": ["validateSeed", "loadSeedFile", "promptForSeed", "detectCurrentGitRepo", "ensureGlobalSeed"]
}
```

---

### Step 4: LLM Generates Refactoring Plan (LLM Analysis) 🤖

**Input**: Reads `step3_code_structure.json`

**What LLM does** (semantic understanding):
1. **Analyzes function purposes** from names and call patterns
   - `ResolveSeed` calls all others → orchestrator pattern
   - `validateSeed` has no callees → independent utility
   - `detectCurrentGitRepo` has no callees → independent utility
   - `loadSeedFile`, `SaveSeed` → I/O operations
   - `promptForSeed` → user interaction

2. **Groups by responsibility** (not by name prefix!)
   - Git operations: `detectCurrentGitRepo`
   - Validation: `validateSeed`
   - File I/O: `loadSeedFile`, `SaveSeed`
   - User prompting: `promptForSeed`
   - Orchestration: `ResolveSeed` (KEEP in original file)

3. **Determines extraction order by coupling**
   - Extract functions with 0 callees first (safe)
   - Then functions with 1-2 callees
   - Keep orchestrators in original file

4. **Identifies preparation needs**
   - Characterization tests to capture behavior
   - DI interfaces for testability
   - Build validation steps

**Output**: `step4_refactoring_plan.md`
```markdown
# Refactoring Plan: seed.go

## Analysis

### Function Purposes (Semantic)
- **ResolveSeed** (118 LOC, complexity 15) - PUBLIC ORCHESTRATOR
  - Implements workflow: local → global → git → validate → prompt
  - Calls: loadSeedFile, validateSeed, promptForSeed, SaveSeed
  - **MUST STAY in seed.go** (public API, orchestration logic)

- **validateSeed** (47 LOC, complexity 8) - Validation
  - GitHub API verification
  - Calls: nothing (coupling 0)
  - Extract to: seed_validation.go

- **detectCurrentGitRepo** (40 LOC, complexity 6) - Git operations
  - Detects git remote
  - Calls: nothing (coupling 0)
  - Extract to: seed_git.go

- **loadSeedFile**, **SaveSeed** - File I/O
  - Disk operations
  - Calls: os package only (coupling 1)
  - Extract to: seed_io.go

- **promptForSeed** (42 LOC, complexity 9) - User interaction
  - Interactive prompting
  - Calls: detectCurrentGitRepo, validateSeed (coupling 2)
  - Extract to: seed_prompt.go

## Proposed Structure

```
seed.go (keep)           - ResolveSeed() orchestrator only
seed_git.go (new)        - detectCurrentGitRepo()
seed_validation.go (new) - validateSeed()
seed_io.go (new)         - loadSeedFile(), SaveSeed()
seed_prompt.go (new)     - promptForSeed()
```

## Extraction Order (by coupling)

1. **Phase 1** (coupling 0):
   - seed_git.go: detectCurrentGitRepo()
   - seed_validation.go: validateSeed()

2. **Phase 2** (coupling 1):
   - seed_io.go: loadSeedFile(), SaveSeed()

3. **Phase 3** (coupling 2):
   - seed_prompt.go: promptForSeed()

## Preparation Required

### Characterization Tests
1. TestResolveSeedLocalFile - captures local config loading
2. TestResolveSeedGitDetection - captures git remote detection
3. TestValidateSeedGitHubAPI - captures validation behavior
4. TestPromptForSeedInteraction - captures prompt flow
5. TestSaveSeedFileWrite - captures save behavior

### DI Interfaces
```go
type FileSystemOps interface {
    ReadFile(path string) ([]byte, error)
    WriteFile(path string, data []byte) error
}

type GitOps interface {
    DetectRemote() (string, error)
}

type UserPrompt interface {
    Ask(question string) (string, error)
}

type GitHubValidator interface {
    ValidateSeed(seed string) error
}
```

## Success Criteria
- All existing tests pass
- New characterization tests pass
- Each file <100 LOC
- Each file complexity <25
- Build validates green
```

---

## Why This Approach Works

### Python's Role (Steps 1-3)
- Find files (git log analysis)
- Calculate metrics (Halstead, complexity)
- Extract structure (functions, calls, imports)
- **OUTPUT**: Raw facts in JSON

### LLM's Role (Step 4+)
- Understand semantic meaning
- Group by responsibility
- Determine safe extraction order
- Generate preparation code
- **OUTPUT**: Executable refactoring plan

### Result
- Python does mechanical work (fast, reliable)
- LLM does semantic work (smart, context-aware)
- Best of both worlds

---

## Example: Why Name-Based Grouping Fails

**Python's approach** (Step 3 - WRONG):
```
Copy_operations:
  - CopyDir, CopyFile
  
Download_operations:
  - DownloadFile, DownloadWithRetry
```
❌ Groups by name prefix (meaningless)
❌ Ignores actual responsibilities
❌ May break orchestrators

**LLM's approach** (Step 4 - CORRECT):
```
filesystem_operations:
  - CopyDir, CopyFile, EnsureDir
  
network_operations:
  - DownloadFile, DownloadWithRetry, FetchMetadata
  
orchestration (keep in original):
  - ProcessFiles (calls Copy + Download)
```
✅ Groups by responsibility
✅ Understands orchestration patterns
✅ Safe extraction order by coupling

---

## Implementation Status

✅ Step 1: `git_hotspot_analyzer` - Complete
✅ Step 2: `code_quality_scorer` - Complete
✅ Step 3: `code-structure-extractor` - Redesigned (facts only)
🔄 Step 4: `LLM plan generator` - Template created (needs real LLM API)
⏳ Step 5-9: Simulated (preparation, extraction, validation, docs)
