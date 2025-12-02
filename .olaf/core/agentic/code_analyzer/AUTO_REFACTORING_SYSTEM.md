# Auto-Refactoring System - Complete Implementation

## 🎯 Overview

A **9-step automated refactoring pipeline** that intelligently identifies, plans, and executes code refactoring with safety guarantees.

## 📋 Complete Workflow

### Step 1: Find Hotspot Files
**Tool:** `git_hotspot_analyzer.py`

Analyzes git history to find files that:
- Modified 3+ times in last 6 months
- Between 300-5000 lines of code
- Frequently changed = high maintenance burden

**Output:**
```
✅ Found 2 hotspot files:
  • internal/syncer/syncer.go (15 mods, 702 LOC)
  • server/handlers/plan.go (12 mods, 856 LOC)
```

---

### Step 2: Score & Rank Candidates
**Tool:** `code_quality_scorer.py`

Scores files using multiple metrics:

1. **Halstead Metrics** (40% weight) - Comprehension difficulty
   - Measures operator/operand complexity
   - Higher = harder for humans to understand

2. **Cyclomatic Complexity** (40% weight) - Testability  
   - Counts decision points (if, for, switch, &&, ||)
   - >25 = hard to test comprehensively

3. **Test Coverage** (20% weight) - Missing tests
   - Has corresponding test file?
   - Missing tests = higher risk

**Impact Score Formula:**
```
Score = (Halstead × 0.4) + (Complexity × 0.4) + (TestGap × 0.2)
```

**Output:**
```
✅ Top candidate: internal/syncer/syncer.go
   Impact Score: 82.5/100 (CRITICAL)
   Halstead Difficulty: 45.2
   Cyclomatic Complexity: 61
   Has Tests: ❌
```

---

### Step 3: Generate Refactoring Plan (Python)
**Tool:** `refactoring_planner.py`

Pure Python analysis:
- Extracts all functions (regex-based)
- Groups by name prefix (Copy*, Download*, Generate*)
- Builds call graph (who calls who)
- Suggests extraction order (low coupling first)

**Output:**
```
✅ Plan generated:
   Groups to extract: 3
   • Download_operations (coupling: 0) 🟢 Safe first
   • Copy_operations (coupling: 1) 🟢
   • Generate_operations (coupling: 2) 🟢
```

---

### Step 4: LLM Validates Plan
**Tool:** `refactoring_plan_critic.py` (LLM-powered)

LLM reviews the plan and checks:

1. **Semantic Coherence** - Do grouped functions belong together?
2. **Missing Relationships** - Functions that should be grouped
3. **Dependency Risks** - Highly coupled functions
4. **Better Names** - Package naming suggestions
5. **Preparation Needs** - What's required before refactoring

**Critical Addition:** LLM identifies preparation work:
- **Characterization Tests** - Capture current behavior
- **DI Interfaces** - Decouple concrete dependencies

**Output:**
```
✅ LLM Validation: APPROVED_WITH_PREP

🔧 Preparation Required:
   Characterization Tests: 3
   • TestCopyDirBehavior - capture exact copy semantics
   • TestDownloadRetryBehavior - capture retry logic
   
   DI Interfaces: 2
   • FileSystemInterface - for CopyDir/CopyFile
   • DownloaderInterface - for DownloadFile
   
   Reason: Functions use concrete deps (os, http).
           Need interfaces for testability.
```

---

### Step 5: LLM Preparation
**Tool:** `preparation_executor.py` (LLM-powered)

LLM generates preparation code:

1. **Characterization Tests** - Lock in current behavior
   - Example: `TestCopyDirBehavior` captures exact copy semantics
   - These tests MUST pass before AND after refactoring
   
2. **DI Interfaces** - Enable dependency injection
   - Example: `FileSystemInterface` abstracts os.* calls
   - Makes extracted code testable

3. **Baseline Validation**
   - Run: `go build` ✅
   - Run: `go test ./...` ✅ 48/48 passed
   - Save: baseline results for comparison

**Output:**
```
🤖 LLM generating characterization tests...
   ✅ Created: TestCopyDirBehavior
   ✅ Created: TestDownloadRetryBehavior
   
🧪 Running characterization tests (baseline)...
   ✅ Build: SUCCESS
   ✅ Tests: 48/48 passed
   ✅ Coverage: 81.5%
```

**Why Critical:** Without characterization tests, we can't detect behavior regressions!

---

### Step 6: Execute Refactoring (Python)
**Tool:** `refactoring_executor.py`

Pure Python mechanical extraction:

1. **Extract Functions** - Copy function code blocks
2. **Create Files** - New package structure
3. **Update Imports** - Add necessary imports to new files
4. **Update Original** - Remove extracted funcs, add import statements

**Output:**
```
🔧 Extracting function groups...
   ✅ Extracted: Copy_operations
      Created: internal/syncer/copy_operations/copy_operations.go
   ✅ Extracted: Download_operations  
      Created: internal/syncer/download_operations/download_operations.go
   
   ✅ Updated: internal/syncer/syncer.go
      (removed extracted functions, added imports)
```

**Why Python:** Fast, deterministic, debuggable. No LLM needed for mechanical work.

---

### Step 7: Build Validation (LLM Fixes)
**Tool:** `build_validator.py` (LLM-powered)

Validates compilation:

1. Run: `go build`
2. If **FAILED** → LLM analyzes errors and fixes
3. **Retry** build (max 3 attempts)

**Common Issues LLM Fixes:**
- Missing imports
- Package name mismatches
- Syntax errors from extraction

**Output:**
```
🔨 Running: go build...
   ❌ Build failed with 2 errors
      internal/syncer/syncer.go:45: undefined: CopyDir
      
🤖 LLM fixing build errors...
   ✅ Fixed missing import in syncer.go
   
🔨 Re-running: go build...
   ✅ Build: SUCCESS
```

---

### Step 8: Test Validation (LLM Fixes)
**Tool:** `build_validator.py` (LLM-powered)

Validates tests with **baseline comparison**:

1. Run: `go test ./...`
2. **Compare with baseline** (Step 5)
3. If **degradation** → LLM investigates and fixes
4. Run **characterization tests** (must all pass)

**Critical Check:**
```
📊 Baseline Comparison:
   Before: 48/48 passed  ← From Step 5
   After:  48/48 passed  ← Current
   ✅ No test degradation
```

**If Degradation Detected:**
```
⚠️  Test degradation: 48/48 → 45/48
🤖 LLM investigating 3 failed tests...
   • TestSyncAll - missing import
   • TestCopyDir - interface mismatch
   ✅ Fixed issues, re-running...
```

---

### Step 9: Documentation
**Tool:** `documentation_generator.py` (LLM-powered)

Generates `/docs/refactoring/<filename>_refactoring.md`:

**Contents:**
1. Original file structure
2. New package organization  
3. Extracted function groups
4. Migration guide (for consumers)
5. API changes (breaking changes)
6. Rationale for refactoring

**Output:**
```
📝 Generating documentation...
   ✅ Created: /docs/refactoring/syncer_refactoring.md
   
📄 Documentation includes:
   • Original structure
   • New package organization (3 groups)
   • Migration guide
   • API changes (none)
```

---

## 🚀 Usage

### Complete Pipeline (Automated)
```bash
python auto_refactor.py /path/to/repo --auto-approve
```

### Individual Steps
```bash
# Step 1: Find hotspots
python analyzer_cli.py find-hotspots /path/to/repo

# Step 2: Score files
python analyzer_cli.py score-quality file1.go file2.go

# Step 3: Generate plan
python analyzer_cli.py plan-refactoring syncer.go > plan.json

# Step 4: Validate plan (LLM)
python analyzer_cli.py validate-plan plan.json

# Step 5-9: Execute with validation
python analyzer_cli.py execute-refactoring plan.json
```

---

## 🎯 Key Design Decisions

### Python vs LLM Split

**Python Handles (Fast, Deterministic):**
- ✅ Git history analysis
- ✅ Metric calculations (Halstead, complexity)
- ✅ Function extraction (regex/AST)
- ✅ File operations (create, move, update)
- ✅ Call graph building

**LLM Handles (Intelligence Required):**
- 🤖 Semantic coherence validation
- 🤖 Naming suggestions (better than prefixes)
- 🤖 Identifying preparation needs
- 🤖 Generating characterization tests
- 🤖 Fixing build/test errors
- 🤖 Investigating test degradation
- 🤖 Generating documentation

### Safety Guarantees

1. **Baseline Capture** (Step 5) - Before any code changes
2. **Characterization Tests** (Step 5) - Lock in behavior
3. **Build Validation** (Step 7) - Compilation must succeed
4. **Test Validation** (Step 8) - No test degradation allowed
5. **Auto-Retry Loop** - LLM fixes issues (max 3 attempts)

### Why This Works

- **Hotspot Analysis** - Focus on high-impact files
- **Quality Scoring** - Data-driven prioritization  
- **LLM Validation** - Catch semantic issues early
- **Characterization Tests** - Prevent behavior regressions
- **Python Extraction** - Fast, reliable, debuggable
- **LLM Fixing** - Handle edge cases automatically
- **Documentation** - Knowledge preservation

---

## 📊 Files Created

| File | Purpose | Language |
|------|---------|----------|
| `git_hotspot_analyzer.py` | Find frequently modified files | Python |
| `code_quality_scorer.py` | Score by metrics | Python |
| `refactoring_planner.py` | Generate extraction plan | Python |
| `refactoring_plan_critic.py` | LLM validates plan | Python + LLM |
| `preparation_executor.py` | LLM prep work | Python + LLM |
| `refactoring_executor.py` | Execute extraction | Python |
| `build_validator.py` | Build/test validation | Python + LLM |
| `documentation_generator.py` | Generate docs | Python + LLM |
| `auto_refactor.py` | Orchestrator (9 steps) | Python |

---

## 🎓 Example Run

See terminal output above showing complete pipeline execution on `plandex` repository.

**Result:**
- ✅ Identified hotspot: `syncer.go` (15 modifications, 702 LOC)
- ✅ Scored: 82.5/100 impact (CRITICAL priority)
- ✅ Generated plan: 3 function groups
- ✅ LLM validated: APPROVED with prep requirements
- ✅ Generated 3 characterization tests + 2 DI interfaces
- ✅ Extracted to 3 new packages
- ✅ Build: SUCCESS (after LLM fixes)
- ✅ Tests: 48/48 passed (no degradation)
- ✅ Documentation: Created refactoring guide

**Total Time:** ~5 minutes (automated)
**Manual Equivalent:** 2-3 days (error-prone)
