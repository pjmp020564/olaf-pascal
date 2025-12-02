# Code Mapper - AI Assistant Prompts

This document contains all the example prompts for using Code Mapper with AI assistants (GitHub Copilot, ChatGPT, Claude, etc.).

---

## ⚠️ PREREQUISITES - READ THIS FIRST

**Before using ANY prompts below, you MUST:**

1. **Read the tool manifest:** Load `LLM_TOOL_MANIFEST.md` from the code-mapper directory to understand tool syntax and capabilities
2. **Navigate to target directory:** Always `cd` to the directory you want to analyze BEFORE running commands
3. **Use relative paths:** Reference the code-mapper tool using relative paths from your working directory

**Example workflow:**
```bash
# Step 1: cd to your project directory
cd /path/to/your/project

# Step 2: Run code-mapper from there using relative path
python /path/to/code-mapper/run.py --foundation . --output-dir ./analysis
```

**Common mistakes to avoid:**
- ❌ Running commands from code-mapper directory
- ❌ Using absolute Windows paths (C:\...) in bash
- ❌ Trying to use `--project-root` flag (doesn't exist)
- ✅ cd to target directory first, then use relative file paths

---

## 📚 Documentation Generation Prompts

### Prompt 1: Initial Documentation Request (Deep Analysis)

```
I need to generate technical documentation for this codebase. Please:

0. **FIRST: Read the code-mapper LLM_TOOL_MANIFEST.md to understand tool syntax**
1. Navigate to the project root directory (cd /path/to/project)
2. Run: python /path/to/code-mapper/run.py --foundation . --output-dir ./analysis

3. **START WITH STRUCTURAL_FILES.md - This is your system discovery map:**
   - Read STRUCTURAL_FILES.md FIRST to identify all tools/applications in the repository
   - Look for build files that indicate separate executables:
     * package.json (Node/JS/TS) → check "main" or "bin" fields
     * go.mod (Go) → look for surrounding main.go files
     * pom.xml (Java) → look for <mainClass> or Application.java
     * requirements.txt/setup.py/pyproject.toml (Python) → look for entry_points, run.py, __main__.py, cli.py
     * Cargo.toml (Rust) → look for [[bin]] sections
   - Each build file = one tool/service/application
   - Note the directory path of each build file - this tells you where to search next

4. **For EACH build file found in STRUCTURAL_FILES.md, explore its surroundings:**
   - Read the build file itself to understand:
     * Entry points (main field, bin field, entry_points, console_scripts)
     * Dependencies (what libraries/frameworks it uses)
     * Project name and purpose
   - Check PROJECT_STRUCTURE.md for the directory containing that build file
   - Use CODE_MAP.md to find code definitions in that directory
   - Example workflow for Python tool with setup.py:
     * Read setup.py → find entry_points: {"console_scripts": ["tool=module.main:main"]}
     * Check CODE_MAP.md for module/main.py definitions
     * Run: python /path/to/code-mapper/run.py --contextual-read "module/main.py:main" --show-related-code

5. **Analyze EACH identified tool/application systematically:**
   - For EACH entry point found (from build file analysis):
     * Run --contextual-read on the main entry function/class to see what it initializes
     * Run --impact-query on the main entry to see what depends on it
     * Document: Tool name, purpose, entry point, key dependencies
   - Example for VSCode extension (package.json with "main": "./dist/extension.js"):
     * Check source: look for src/extension.ts in CODE_MAP.md
     * Run: python /path/to/code-mapper/run.py --contextual-read "src/extension.ts:activate"
     * Run: python /path/to/code-mapper/run.py --impact-query "src/extension.ts:activate"

6. **Trace Core Services and Dependencies:**
   - From contextual-read results, identify core services/managers/controllers initialized
   - For EACH core service:
     * Run --impact-query to find who uses it
     * Run --contextual-read to understand its implementation
   - Build dependency graph: what imports what, what calls what

7. **Analyze Infrastructure and Configuration (from STRUCTURAL_FILES.md):**
   - CI/CD: .github/workflows/, .gitlab-ci.yml, Jenkinsfile, .circleci/
   - Containerization: Dockerfile, docker-compose.yml
   - Orchestration: helm/, kubernetes/, k8s/
   - IaC: terraform/, cloudformation/, bicep/
   - Document deployment architecture and runtime environment

8. **Create comprehensive architecture document:**
   - **System Overview**: List ALL tools/services/applications (from STRUCTURAL_FILES.md analysis)
   - **Entry Points Map**: Table with [Tool Name | Build File | Entry Point | Purpose]
   - **Technology Stack**: Languages, frameworks, build tools per application
   - **Core Services**: Key classes/modules and dependency chains (from impact analysis)
   - **Data Flow**: How components interact (from contextual-read analysis)
   - **Infrastructure**: Deployment, containerization, CI/CD pipelines
   - **Critical Dependencies**: What would break if modified (from impact-query)

**Critical workflow summary:**
1. Read STRUCTURAL_FILES.md → find all build files
2. For each build file → read it to find entry points
3. For each entry point → use CODE_MAP.md to locate source
4. For each source → use --contextual-read and --impact-query
5. Synthesize findings into architecture document

This approach ensures you discover ALL tools in the system before diving deep into any one tool.
```

### Prompt 2: Deep Dive Documentation

```
Based on the foundation files in ./analysis, I want detailed documentation for the [SPECIFIC MODULE/COMPONENT]. Please:

0. **FIRST: Ensure you've read LLM_TOOL_MANIFEST.md**
1. Navigate to the module/directory you want to analyze (cd /path/to/module)
2. Use --contextual-read to understand the main classes in this module
   Example: python /path/to/code-mapper/run.py --contextual-read "file.py:ClassName" --show-related-code
3. Use --impact-query to find all dependencies and usages
   Example: python /path/to/code-mapper/run.py --impact-query "file.py:ClassName"
3. Document:
   - Purpose and responsibilities of each class
   - Public APIs and their usage
   - Internal dependencies
   - External dependencies (what uses this module)
   - Configuration and setup requirements

Output should be in markdown format suitable for developer documentation.
```

### Prompt 3: End-to-End Flow Documentation

```
I need to document how [SPECIFIC FEATURE/WORKFLOW] works end-to-end. Please:

1. Start from the entry point in ./analysis/CODE_MAP.md
2. Use --contextual-read and --impact-query to trace the complete execution flow
3. Create a sequence diagram or flowchart showing:
   - Which modules are involved
   - Order of execution
   - Data transformations
   - External service calls
   - Error handling paths

Include code snippets for key decision points and transformations.
```

---

## 🔧 Refactoring Analysis Prompts

### Prompt 1: Refactoring Impact Assessment

```
I want to refactor [CLASS/FUNCTION] in [FILE]. Before making changes, please:

1. Run: python run.py --impact-query "[FILE]:[SYMBOL]"
2. Run: python run.py --contextual-read "[FILE]:[SYMBOL]" --show-related-code
3. Analyze and report:
   - How many files depend on this?
   - What are the current interfaces/contracts?
   - Are there any circular dependencies?
   - What's the risk level of this refactoring? (low/medium/high)
   - What's the recommended refactoring strategy?

Provide a detailed impact assessment before we proceed.
```

### Prompt 2: Safe Refactoring Plan

```
I need to [DESCRIBE REFACTORING - e.g., "split this large class", "extract this interface", "rename this function"]. Please:

1. Use --impact-query to find all usages
2. Use --contextual-read to understand current implementation
3. Create a detailed refactoring plan that includes:
   - Step-by-step execution order
   - Files that need changes (in order)
   - Interface changes and migration strategy
   - Tests that need to be updated
   - Risk mitigation strategies
   - Rollback plan if issues arise

Ensure the plan maintains backward compatibility where possible.
```

### Prompt 3: Dependency Cleanup Analysis

```
I want to clean up dependencies and remove unused code. Please:

1. Run: python run.py --foundation .
2. Analyze CODE_MAP.md to identify:
   - Classes/functions with no references in impact queries
   - Modules with circular dependencies
   - Dead code that can be safely removed
   - Overly complex dependency chains

For each issue found:
- Explain the problem
- Assess the safety of removal/refactoring
- Suggest the cleanup approach
- Provide the specific commands to execute

Prioritize by impact (remove dead code first, then simplify dependencies).
```

---

## 🎯 Impact Analysis Prompts

### Prompt 1: Change Impact Assessment

```
I need to modify [FILE]:[FUNCTION/CLASS]. Before I make changes, please assess the impact:

1. Run: python run.py --impact-query "[FILE]:[SYMBOL]"
2. For each dependent file found, run: python run.py --contextual-read "[FILE]:[SYMBOL]"
3. Generate an impact report that includes:
   - Total number of files affected
   - Risk level (low/medium/high)
   - Critical paths (if any)
   - Required test coverage
   - Recommended testing strategy
   - Safe change approach

Highlight any dependencies in production-critical code paths.
```

### Prompt 2: API Change Planning

```
I want to change the signature/behavior of [API/FUNCTION]. Please analyze:

1. Run --impact-query to find all callers
2. Run --contextual-read with --show-related-code for each caller
3. For this API change, determine:
   - Can we make it backward compatible?
   - How many callers need updates?
   - What's the migration path?
   - Are there any dangerous usage patterns?
   - What's the recommended deprecation strategy?

Provide a detailed plan for rolling out this change safely.
```

### Prompt 3: Dependency Risk Analysis

```
I'm concerned about dependencies on [MODULE/LIBRARY]. Please analyze the risk:

1. Run: python run.py --foundation .
2. Use --impact-query to trace all usages of this module
3. Generate a risk report covering:
   - How deeply embedded is this dependency?
   - What would break if we removed/replaced it?
   - Are there alternative implementations available?
   - What's the cost/effort of removing this dependency?
   - Is this dependency in critical paths?

Recommend whether to: keep as-is, isolate/wrap, or remove/replace.
```

---

## 🏷️ API Naming & Signature Improvement Prompts

### Prompt 1: Signature Quality Analysis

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

### Prompt 2: Function Name Clarity Audit

```
I want to audit function/method names in [FILE/MODULE] for clarity and intent. Please:

1. Run: python run.py --foundation . --output-dir ./analysis
2. Extract all function/method names from CODE_MAP.md
3. Categorize by clarity level:
   
   **CLEAR** (self-documenting):
   - Names clearly express intent
   - No context needed to understand purpose
   Example: `calculateTotalPrice()`, `validateEmailFormat()`
   
   **VAGUE** (needs improvement):
   - Generic verbs: process, handle, manage, execute, run
   - Ambiguous nouns: data, info, temp, value, result
   Example: `processData()`, `handleRequest()`, `getData()`
   
   **MISLEADING** (urgent rename needed):
   - Name doesn't match actual behavior
   - Confusing or contradictory
   Example: `validate()` that also modifies state

4. For each VAGUE or MISLEADING function:
   a. Run: python run.py --contextual-read "[FILE]:[FUNCTION]" --show-related-code
   b. Understand actual behavior
   c. Propose better name that describes actual purpose
   d. Run: python run.py --impact-query "[FILE]:[FUNCTION]"
   e. Assess rename impact (callers, tests, documentation)

5. Generate prioritized improvement list:
   - Priority 1 (MISLEADING): Urgent renames with full impact analysis
   - Priority 2 (VAGUE + HIGH usage): Important renames with impact
   - Priority 3 (VAGUE + LOW usage): Nice-to-have improvements

For Priority 1 and 2 items, provide full API Impact Analysis using TEMPLATE_API_IMPACT_ANALYSIS.md.
```

### Prompt 3: Parameter Design Analysis

```
Analyze the parameter design of [FUNCTION/METHOD] in [FILE] to identify improvement opportunities:

1. Run: python run.py --contextual-read "[FILE]:[FUNCTION]" --show-related-code
2. Examine the current signature and evaluate:
   
   **Parameter Count:**
   - Count: [N] parameters
   - Acceptable: ≤ 3-4 parameters
   - Code smell: > 5 parameters (consider options object/struct)
   
   **Boolean Flags:**
   - Identify any boolean parameters
   - Check if they control different code paths (sign of SRP violation)
   - Suggest: Replace with strategy pattern or separate functions
   
   **Parameter Naming:**
   - Single-letter or abbreviated names (x, tmp, val, etc.)
   - Inconsistent naming conventions
   - Suggest: Descriptive, consistent names
   
   **Parameter Order:**
   - Required vs optional parameters
   - Consistency with similar functions
   - Suggest: Required first, optional last; group related params
   
   **Primitive Obsession:**
   - Using primitives for domain concepts
   - Suggest: Introduce value objects/types

3. Run: python run.py --impact-query "[FILE]:[FUNCTION]"
4. Analyze caller usage patterns:
   - Do callers frequently pass same values?
   - Are there common combinations of parameters?
   - Would default values help?

5. Propose improved signature(s):
   
   **Option A: Extract Options Object**
   ```
   // Before
   function(param1, param2, param3, flag1, flag2, param4)
   
   // After  
   function(options: {param1, param2, param3, flag1, flag2, param4})
   ```
   
   **Option B: Split Function**
   ```
   // Before
   function(data, mode) // mode controls behavior
   
   // After
   functionModeA(data)
   functionModeB(data)
   ```
   
   **Option C: Builder Pattern**
   [If applicable]

6. For each option, provide full impact analysis using TEMPLATE_API_IMPACT_ANALYSIS.md:
   - Callers affected
   - Migration complexity
   - Backward compatibility strategy
   - Testing requirements

Choose the option that best balances:
- Code clarity and maintainability
- Caller impact (minimize breaking changes)
- Consistency with codebase patterns
```

### Prompt 4: API Consistency Analysis Across Module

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

### Prompt 5: Combined Naming + Impact Analysis Workflow

```
Complete workflow for improving a specific API signature with full impact analysis:

**TARGET:** [FILE]:[FUNCTION/METHOD]

**Step 1: Understand Current State**
```bash
python run.py --contextual-read "[FILE]:[FUNCTION]" --show-related-code
```
- Understand what the function actually does
- Identify naming/design issues

**Step 2: Assess Current Usage**
```bash
python run.py --impact-query "[FILE]:[FUNCTION]"
```
- Count callers
- Identify usage patterns
- Assess change risk

**Step 3: Analyze Signature Quality**
Evaluate:
- [ ] Function name clarity (1-10 scale)
- [ ] Parameter names descriptive (yes/no for each)
- [ ] Parameter count reasonable (≤4 ideal)
- [ ] Boolean flags present (code smell if yes)
- [ ] Return type clear (yes/no)
- [ ] Consistent with codebase (yes/no)

**Step 4: Propose Improvements**
For each issue found, propose:
1. What: Specific change (rename, restructure, split)
2. Why: Rationale (clarity, consistency, best practice)
3. How: Exact new signature

**Step 5: Generate Full Impact Analysis**
Using TEMPLATE_API_IMPACT_ANALYSIS.md structure, provide:
- Current vs proposed signature comparison
- All callers with required changes
- Migration patterns (before/after code)
- Backward compatibility strategy
- Testing requirements
- Risk assessment
- Rollback plan

**Step 6: Recommendation**
Recommend: [PROCEED / DEFER / REJECT]
Reasoning: [Based on impact vs benefit analysis]

**Output:** Complete API Impact Analysis report ready for implementation.
```

---

## 🚀 Quick Reference Templates

### Generic Analysis Prompt

```
Please analyze [FILE/MODULE/CLASS/FUNCTION] using code_mapper:

1. Run: python run.py --foundation . (if not done yet)
2. Run: python run.py --impact-query "[TARGET]"
3. Run: python run.py --contextual-read "[TARGET]" --show-related-code
4. Summarize:
   - What this code does
   - What it depends on
   - What depends on it
   - Any notable patterns or issues
```

### Before-Change Checklist Prompt

```
Before I modify [TARGET], please complete this safety checklist:

[ ] Run --foundation to ensure we have the current state
[ ] Run --impact-query to find all dependencies
[ ] Identify test coverage for affected code
[ ] Check for circular dependencies
[ ] Note any production-critical paths
[ ] Estimate risk level (low/medium/high)
[ ] Recommend safest approach to make the change

Provide results for each checklist item.
```

### Documentation Sprint Prompt

```
I need complete documentation for this project. Please:

1. Generate foundation files for the entire codebase
2. Create documentation sections for:
   - Architecture Overview
   - Core Components
   - API Reference
   - Data Models
   - Infrastructure & Deployment
   - Testing Strategy

For each section:
- Use appropriate code_mapper commands
- Include diagrams where helpful
- Provide code examples
- Link related components

Output as markdown files ready for documentation site.
```

---

## 🧪 Testing & Testability Analysis Prompts

### Prompt 1: Test Coverage Detection

```
Analyze test coverage for [FILE/MODULE]:

1. Run: python run.py --foundation . --output-dir ./analysis
2. Review CODE_MAP.md to identify all source files in [MODULE]
3. For each source file, detect corresponding test files:
   
   **Common Test File Patterns:**
   - Python: `test_[file].py`, `[file]_test.py`, `tests/test_[file].py`
   - JavaScript/TypeScript: `[file].test.js`, `[file].spec.js`, `__tests__/[file].js`
   - Go: `[file]_test.go` (same directory)
   - Java: `[File]Test.java` in `src/test/java/...`
   - C#: `[File]Tests.cs` in separate test project
   
4. For each source file without tests, run:
   python run.py --impact-query "[FILE]:[PRIMARY_CLASS_OR_FUNCTION]"
   
5. Categorize by test coverage:
   
   **✅ TESTED (has test file):**
   - Source: `src/api/users.py`
   - Tests: `tests/test_users.py`
   - Coverage: Check if all public functions are tested
   
   **⚠️ PARTIALLY TESTED:**
   - Source: `src/utils/validators.py`
   - Tests: `tests/test_validators.py` (exists but incomplete)
   - Missing: Some public functions have no tests
   
   **❌ UNTESTED (no test file):**
   - Source: `src/helpers/formatting.py`
   - Tests: None found
   - Risk: [HIGH/MEDIUM/LOW based on usage from impact-query]

6. Generate test coverage report:
   - Total files: [N]
   - Tested: [N] ([%])
   - Partially tested: [N] ([%])
   - Untested: [N] ([%])
   - High-risk untested: [N] (files with many dependents)

Output: List of untested files prioritized by risk (usage count from impact-query)
```

### Prompt 2: Testability Analysis (Dependency Injection & Coupling)

```
Analyze testability of [FILE] to identify testing challenges:

1. Run: python run.py --contextual-read "[FILE]" --show-related-code
2. Examine code for testability anti-patterns:

   **Dependency Injection Analysis:**
   
   ✅ **TESTABLE (uses DI):**
   ```python
   # Constructor injection
   class UserService:
       def __init__(self, db_client, email_service):  # ✅ Dependencies injected
           self.db = db_client
           self.email = email_service
   ```
   
   ❌ **HARD TO TEST (no DI):**
   ```python
   # Direct instantiation
   class UserService:
       def __init__(self):
           self.db = DatabaseClient()  # ❌ Hardcoded dependency
           self.email = EmailService()  # ❌ Cannot mock
   ```
   
   **Global State Analysis:**
   
   ❌ **Hard to test:**
   - Uses global variables
   - Modifies module-level state
   - Reads from `os.environ` directly (no abstraction)
   - Uses `datetime.now()` without injection
   
   ✅ **Testable:**
   - Pure functions (no side effects)
   - Dependencies passed as parameters
   - Time/randomness injected
   
   **External Dependencies:**
   
   ❌ **Hard to test:**
   - Direct filesystem access (`open()`, `os.path`)
   - Direct network calls (`requests.get()`)
   - Direct database queries (no abstraction layer)
   
   ✅ **Testable:**
   - Abstracted behind interfaces/protocols
   - Uses dependency injection
   - Easy to mock

3. Score testability (1-10):
   
   **Score Factors:**
   - Dependency Injection: [0-3 points]
   - Low Coupling: [0-3 points]
   - No Global State: [0-2 points]
   - Pure Functions: [0-2 points]
   
   **Score Interpretation:**
   - 8-10: Highly testable (DI, low coupling)
   - 5-7: Moderately testable (some issues)
   - 1-4: Hard to test (refactoring recommended)

4. Run impact analysis to assess refactoring risk:
   python run.py --impact-query "[FILE]:[CLASS_NAME]"
   
5. Generate testability improvement recommendations:
   
   **For LOW testability score:**
   - Extract interfaces for external dependencies
   - Use constructor injection instead of direct instantiation
   - Remove global state access
   - Introduce configuration objects for environment/time
   
   **Example Refactoring:**
   ```python
   # Before (testability: 3/10)
   class EmailSender:
       def send(self, to, subject, body):
           smtp = smtplib.SMTP('smtp.gmail.com')  # ❌ Hardcoded
           smtp.sendmail('from@example.com', to, ...)
   
   # After (testability: 9/10)
   class EmailSender:
       def __init__(self, smtp_client, from_address):  # ✅ DI
           self.smtp = smtp_client
           self.from_address = from_address
       
       def send(self, to, subject, body):
           self.smtp.sendmail(self.from_address, to, ...)
   ```

6. Output report with:
   - Testability score
   - Identified anti-patterns
   - Refactoring recommendations
   - Impact analysis (how many files affected if refactored)

Format: Follow TEMPLATE_TESTABILITY_ANALYSIS.md structure
```

### Prompt 3: Test File Pairing Checker

```
Quick check: Does [FILE] have a corresponding test file?

1. Identify file location and name
2. Check common test file patterns:
   
   **Python:**
   - `tests/test_[filename].py`
   - `test_[filename].py` (same dir)
   - `[filename]_test.py`
   
   **JavaScript/TypeScript:**
   - `[filename].test.js/ts`
   - `[filename].spec.js/ts`
   - `__tests__/[filename].js/ts`
   
   **Go:**
   - `[filename]_test.go` (same directory)
   
   **Java:**
   - `src/test/java/.../[ClassName]Test.java`
   
3. If test file found:
   - ✅ Report location
   - Review CODE_MAP.md to check test function count
   - Estimate coverage completeness
   
4. If NO test file found:
   - ❌ Report missing
   - Run: python run.py --impact-query "[FILE]:[MAIN_SYMBOL]"
   - Assess risk: HIGH (many dependents) or LOW (few dependents)
   - Recommend: Create test file if HIGH risk

Output: Simple yes/no with test file path or recommendation to create tests
```

### Prompt 4: Test Coverage Analysis

**Goal**: Understand if the code has enough test coverage, and whether existing tests for complex files are sufficient.

**Two simple questions to answer:**
1. **Does the codebase have enough test coverage?**
2. **For the most complex files, are the current tests sufficient?**

---

#### Step 1: Collect Data

```bash
cd [PROJECT_ROOT]
python /path/to/code-mapper/run.py --test-coverage . --output-dir ./analysis
```

This creates: `test_coverage_data.json` with **pre-computed analysis**:
- `summary` - overall coverage stats
- `top_5_complex_files` - 5 most complex files by function count
- `zero_coverage_modules` - modules with 0% coverage (sorted by risk)
- `by_module`, `by_language` - aggregated stats

---

#### Step 2: Read and Format Report

**The Python script already did the analysis!** You just need to:

1. **Read `test_coverage_data.json`**
2. **Use the pre-computed fields**:
   - `data['summary']` - for overall coverage
   - `data['top_5_complex_files']` - already sorted, just format it
   - `data['zero_coverage_modules']` - already sorted by function count
3. **Follow `TEMPLATE_TEST_COVERAGE_REPORT.md`** structure
4. **Write the report** - just fill in the template with the data

**No analysis needed** - everything is pre-computed in the JSON!

---

#### Example: Using Pre-computed Data

```python
import json

with open('analysis/test_coverage_data.json', 'r') as f:
    data = json.load(f)

# Question 1: Overall coverage
summary = data['summary']
print(f"Files with tests: {summary['tested_files']} / {summary['total_files']} ({summary['file_coverage']}%)")

# Modules with 0% coverage (already computed!)
for module in data['zero_coverage_modules'][:3]:
    print(f"- {module['module_name']}: {module['total_files']} files, {module['total_functions']} functions")

# Question 2: Top 5 complex files (already sorted!)
for file in data['top_5_complex_files']:
    print(f"{file['file_name']}: {file['functions_count']} functions, has_test={file['has_test']}")
```
- GitHub CLI token management
- Private repository support
- 10 external dependencies

**Test Status:** ✅ HAS TESTS (githubService.test.js)

**Dependencies (from --contextual-read):**
- vscode, axios, semver, crypto (node)
- ConfigResolver, Logger (internal)
- GitHub CLI integration via child_process

**Impact (from --impact-query):**
- Used by: **2 critical files** (bundleCacheManager.ts, updateManager.ts)
- Core service for all GitHub operations
- Risk if broken: **CRITICAL** - entire extension fails without GitHub access

**Test Sufficiency:** ⚠️ NEEDS MANUAL REVIEW
- Test file exists but 0% function coverage detected
- Likely uses it()/describe() patterns that can't be auto-matched
- Must verify manually that tests cover:
  - GitHub CLI authentication flow
  - Private repo access scenarios
  - Error handling (401, 403, 404)
  - Token retrieval and validation

**Mock Complexity:** HIGH (10+ mocks: axios, vscode.workspace, child_process, crypto)

**Recommendation:**
```bash
# Review existing tests
cat vscode-extension/src/test/suite/githubService.test.js | grep -E "it\(|describe\("

# If gaps found, add tests for critical scenarios
```

---

### 2. enhancedInstallationManager.ts - CRITICAL
**Complexity Factors:**
- 24 functions, NO test coverage
- Orchestrates installation with file integrity verification
- 10 dependencies including FileIntegrityService

**Test Status:** ❌ NO TESTS

**Dependencies (from --contextual-read):**
- FileIntegrityService, InstallationManager
- vscode, fs, path, os

**Impact (from --impact-query):**
- Used by: **0 files** detected
- May be entry point or potentially unused code
- Risk if broken: **MEDIUM** (low usage, but if used it's critical)

**Test Sufficiency:** ❌ COMPLETELY MISSING

**Mock Complexity:** HIGH (10 mocks needed)

**Recommendation:**
```bash
# First verify if this is actually used
python run.py --impact-query "vscode-extension/src/services/enhancedInstallationManager.ts:EnhancedInstallationManager"

# If used: CREATE TESTS IMMEDIATELY (entry point with no coverage)
# If unused: Consider removing dead code
```

---

[Continue for files 3-5...]

---

## Recommendations

### Immediate Actions (Week 1)
1. **Manually verify githubService test coverage**:
   - Check if GitHub CLI auth scenarios are tested
   - Verify private repo access is covered
   - Add missing error scenario tests

2. **Investigate enhancedInstallationManager usage**:
   - If actively used: Create comprehensive test suite
   - If unused: Remove to reduce maintenance burden

### Short-term Goals (Month 1)
1. **Achieve 40% function coverage** in services module
2. **Prioritize by risk**:
   - Test all GitHub integration code
   - Test installation workflows
   - Cover command handlers

### Long-term Goals (Quarter 1)
1. **Target 70% function coverage** across project
2. **Establish testing standards**:
   - Require tests for new functions
   - Add pre-commit coverage checks
   - Set up CI/CD coverage reporting

---

## How to Use This Report

1. **Start with "Top 5 Most Complex Files"** section - these are your highest-risk gaps
2. **For each file**, use the provided commands to understand implementation
3. **Run impact queries** to understand dependencies before writing tests
4. **Track progress** by re-running weekly:
   ```bash
   python run.py --test-coverage . --output-dir ./analysis
   ```

---

**Generated by**: code-mapper v0.1.0 + LLM deep analysis  
**Documentation**: See `.olaf/core/scripts/code-mapper/PROMPTS.md` - Prompt 4
```

---

**Use Cases**:
- Find the most critical untested code (not just any untested code)
- Understand WHY certain files are complex and risky
- Prioritize test creation based on actual impact
- Assess existing test quality (are 31 tests for githubService enough?)

**Key Insight**: This approach finds **meaningful** gaps, not just counting files without tests.

### Prompt 5: Mock Complexity Analysis

```
Analyze how difficult it would be to write tests for [FILE]:

1. Run: python run.py --contextual-read "[FILE]:[CLASS/FUNCTION]" --show-related-code
2. Count external dependencies (from DEPENDS ON section):
   
   **Dependency Categories:**
   - **Standard library**: Easy to mock (0.5 points each)
   - **Third-party libraries**: Moderate effort (1 point each)
   - **Database/Network**: Hard to mock (2 points each)
   - **Filesystem**: Moderate (1 point each)
   - **Internal modules**: Easy if using DI (0.5 points), hard otherwise (1.5 points)

3. Calculate mock complexity score:
   
   **Score = Sum of all dependency points**
   
   - 0-3: Easy to test (few mocks needed)
   - 4-7: Moderate (several mocks required)
   - 8+: Complex (many mocks, consider refactoring)

4. Identify specific mocking needs:
   
   **Example:**
   ```
   Function: `process_payment(user_id, amount)`
   Dependencies:
   - database.get_user() → Mock database (2 points)
   - payment_gateway.charge() → Mock API (2 points)
   - email_service.send() → Mock email (1 point)
   - logging.info() → Standard lib (0.5 points)
   
   Total: 5.5 points (Moderate complexity)
   
   Mocks needed:
   1. Database mock (return fake user)
   2. Payment gateway mock (return success/failure)
   3. Email service mock (verify called)
   ```

5. Recommend testing strategy:
   - **Easy (0-3):** Unit tests with minimal mocking
   - **Moderate (4-7):** Unit tests with multiple mocks OR integration tests
   - **Complex (8+):** Refactor to reduce dependencies, then unit test

Output: Mock complexity score with detailed breakdown and testing strategy
```

---

## 🌐 REST API & GraphQL Analysis

### Prompt 1: REST API Endpoint Discovery & Documentation

```
I need to analyze all REST API endpoints in this codebase. Please:

1. Run foundation analysis to get full codebase structure:
   ```bash
   python /path/to/code-mapper/run.py --foundation . --output-dir ./analysis
   ```

2. **Identify REST API frameworks** from STRUCTURAL_FILES.md and CODE_MAP.md:
   - **Python:** Flask, FastAPI, Django REST, Tornado
     * Look for: `@app.route`, `@router.get/post`, `class APIView`, `RequestHandler`
   - **JavaScript/TypeScript:** Express, NestJS, Fastify, Koa
     * Look for: `app.get/post`, `@Controller()`, `@Get()`, `fastify.route`
   - **Java:** Spring Boot, JAX-RS, Jersey
     * Look for: `@RestController`, `@GetMapping`, `@Path`, `@GET`
   - **Go:** Gin, Echo, Chi, net/http
     * Look for: `router.GET`, `e.GET`, `http.HandleFunc`
   - **C#/.NET:** ASP.NET Core, WebAPI
     * Look for: `[ApiController]`, `[HttpGet]`, `[Route]`

3. **Search for endpoint definitions** using grep:
   ```bash
   # Python Flask/FastAPI
   python /path/to/code-mapper/run.py --grep "@(app|router)\.(get|post|put|delete|patch)" --is-regex --include-pattern "**/*.py"
   
   # JavaScript Express
   python /path/to/code-mapper/run.py --grep "(app|router)\.(get|post|put|delete|patch)" --is-regex --include-pattern "**/*.{js,ts}"
   
   # Java Spring Boot
   python /path/to/code-mapper/run.py --grep "@(GetMapping|PostMapping|PutMapping|DeleteMapping|RequestMapping)" --is-regex --include-pattern "**/*.java"
   
   # Go
   python /path/to/code-mapper/run.py --grep "\.(GET|POST|PUT|DELETE|PATCH)\(" --is-regex --include-pattern "**/*.go"
   ```

4. For each discovered endpoint, use contextual read to analyze:
   ```bash
   python /path/to/code-mapper/run.py --contextual-read "api/routes.py:create_user" --show-related-code
   ```

5. **Document each endpoint** with:
   - **HTTP Method & Path:** GET /api/users/{id}
   - **Handler function:** Location and signature
   - **Request body schema:** Expected fields and types
   - **Response schema:** Return type and structure
   - **Authentication:** Required auth (JWT, API key, etc.)
   - **Validation:** Input validation logic
   - **Error handling:** HTTP status codes used
   - **Dependencies:** Services/repositories called
   - **Business logic location:** Where core logic lives

6. **Identify REST API issues:**
   - ❌ Missing error handling (no try/catch, no status codes)
   - ❌ Inconsistent response formats (some return JSON, others plain text)
   - ❌ Missing input validation
   - ❌ Direct database access in handlers (should use service layer)
   - ❌ No authentication/authorization checks
   - ❌ Inconsistent naming (GET /getUser vs GET /users)
   - ❌ Missing API versioning
   - ❌ No rate limiting
   - ❌ Large handlers (business logic mixed with HTTP concerns)

7. Generate a REST API inventory table:

| Method | Path | Handler | Auth | Validation | Issues | Improvement |
|--------|------|---------|------|------------|--------|-------------|
| GET | /api/users | getUserList() | ✅ JWT | ✅ Query params | None | - |
| POST | /api/users | createUser() | ❌ None | ❌ Missing | Auth, Validation | Add JWT + schema validation |

Output: Complete REST API documentation with improvement recommendations using TEMPLATE_API_IMPACT_ANALYSIS.md
```

---

### Prompt 2: GraphQL Schema & Resolver Analysis

```
I need to analyze GraphQL schema and resolvers in this codebase. Please:

1. Run foundation analysis:
   ```bash
   python /path/to/code-mapper/run.py --foundation . --output-dir ./analysis
   ```

2. **Identify GraphQL frameworks** from STRUCTURAL_FILES.md:
   - **Python:** Graphene, Strawberry, Ariadne
     * Look for: `graphene.ObjectType`, `@strawberry.type`, schema.graphql
   - **JavaScript/TypeScript:** Apollo Server, GraphQL.js, TypeGraphQL, Nexus
     * Look for: `typeDefs`, `resolvers`, `@ObjectType()`, schema.graphql
   - **Java:** GraphQL Java, DGS Framework
     * Look for: `GraphQLSchema`, `@DgsComponent`, schema.graphqls
   - **Go:** gqlgen, graphql-go
     * Look for: schema.graphql, resolver.go

3. **Find GraphQL schema files:**
   ```bash
   python /path/to/code-mapper/run.py --grep "\.graphql$" --is-regex
   ```

4. **Search for resolver definitions:**
   ```bash
   # Python Graphene
   python /path/to/code-mapper/run.py --grep "def resolve_" --is-regex --include-pattern "**/*.py"
   
   # JavaScript/TypeScript
   python /path/to/code-mapper/run.py --grep "resolvers\s*[:=]" --is-regex --include-pattern "**/*.{js,ts}"
   
   # Java DGS
   python /path/to/code-mapper/run.py --grep "@DgsQuery|@DgsMutation" --is-regex --include-pattern "**/*.java"
   ```

5. For each resolver, analyze with contextual read:
   ```bash
   python /path/to/code-mapper/run.py --contextual-read "resolvers/user.ts:Query.user" --show-related-code
   ```

6. **Document GraphQL API structure:**
   
   **Schema Type Coverage:**
   - Queries: [list all queries with return types]
   - Mutations: [list all mutations with input/return types]
   - Subscriptions: [list subscriptions if any]
   - Custom Types: [list object types, interfaces, unions]

   **Resolver Analysis for each field:**
   - **Field:** Query.users(filter: UserFilter)
   - **Resolver location:** resolvers/user.ts:resolveUsers
   - **Data source:** UserService.findAll()
   - **N+1 query risk:** ⚠️ YES - loads related data in loop
   - **Caching:** ❌ No DataLoader
   - **Authorization:** ✅ @requireAuth directive
   - **Input validation:** ✅ UserFilter schema
   - **Error handling:** ⚠️ Throws generic errors

7. **Identify GraphQL-specific issues:**
   - ❌ **N+1 query problem:** Resolvers fetching related data without DataLoader
   - ❌ **No query depth limiting:** Risk of malicious deep queries
   - ❌ **Missing field-level authorization:** Only root-level auth
   - ❌ **No query complexity analysis:** Could be resource-intensive
   - ❌ **Over-fetching:** Returning unnecessary fields
   - ❌ **Inconsistent error handling:** Mix of throw/return null
   - ❌ **No caching strategy:** Every query hits database
   - ❌ **Schema-resolver mismatch:** Schema defines fields without resolvers

8. **Performance analysis:**
   - Run impact query on data loaders/repositories:
     ```bash
     python /path/to/code-mapper/run.py --impact-query "repositories/user.py:findById"
     ```
   - Identify which resolvers call this (potential N+1 if in loops)

9. Generate GraphQL API inventory:

| Type | Field | Resolver | Data Source | N+1 Risk | Auth | Issues |
|------|-------|----------|-------------|----------|------|--------|
| Query | users | resolveUsers() | DB direct | ⚠️ Medium | ✅ | No DataLoader |
| Mutation | createUser | createUser() | UserService | ✅ None | ✅ | - |
| Query | user.posts | resolvePosts() | PostRepo | 🔴 HIGH | ❌ | N+1 + No auth |

Output: Complete GraphQL API documentation with performance and security recommendations using TEMPLATE_API_IMPACT_ANALYSIS.md
```

---

### Prompt 3: REST API Consistency & Best Practices Audit

```
I need to audit REST API endpoints for consistency and adherence to best practices. Please:

1. Run foundation analysis and identify all endpoints (see Prompt 1 steps 1-3)

2. **Analyze REST API consistency across:**

   **a) Naming conventions:**
   - Plural vs singular nouns: `/user` vs `/users`
   - Verb usage: `/getUser` (❌) vs `/users/{id}` (✅)
   - Case style: camelCase vs snake_case vs kebab-case
   - Nesting patterns: `/users/{id}/posts` consistency

   **b) Response format consistency:**
   ```bash
   # Analyze response structures using contextual read
   python /path/to/code-mapper/run.py --contextual-read "api/users.py:get_user" --show-related-code
   ```
   - Success responses: `{"data": {...}}` vs `{...}` vs `{"result": {...}}`
   - Error responses: `{"error": "..."}` vs `{"message": "..."}` vs `{"errors": [...]}`
   - Pagination: `{"page": 1, "items": [...]}` vs `{"data": [...], "meta": {...}}`
   - Timestamps: ISO 8601 vs Unix vs custom format

   **c) HTTP status code usage:**
   - 200 vs 201 for creation
   - 204 vs 200 for deletion
   - 404 vs 400 for not found
   - 401 vs 403 for auth failures

   **d) Authentication patterns:**
   - Header-based: `Authorization: Bearer <token>`
   - Cookie-based
   - API key: `X-API-Key`
   - Inconsistent usage across endpoints

3. **Check REST best practices violations:**
   - ❌ Using GET for state-changing operations
   - ❌ Returning HTML from API endpoints
   - ❌ No CORS configuration
   - ❌ Sensitive data in URLs/query params
   - ❌ Missing Content-Type headers
   - ❌ No API versioning (/v1/, /v2/)
   - ❌ PATCH vs PUT usage incorrect

4. **Document inconsistencies** (similar to API Consistency Analysis):
   - List all patterns found
   - Severity: HIGH/MEDIUM/LOW
   - Recommended canonical pattern
   - Files to update

5. Generate REST API improvement roadmap using phases from TEMPLATE_API_IMPACT_ANALYSIS.md

Output: Consistency audit report with prioritized improvements using TEMPLATE_API_CONSISTENCY_ANALYSIS.md
```

---

### Prompt 4: API Security & Validation Analysis

```
I need to analyze REST API and GraphQL security practices. Please:

1. Run foundation analysis to map codebase

2. **Identify authentication/authorization mechanisms:**
   ```bash
   # Search for auth decorators/middleware
   python /path/to/code-mapper/run.py --grep "@(require_auth|authenticated|authorized|auth_required)" --is-regex --include-pattern "**/*.py"
   
   # Search for JWT/token validation
   python /path/to/code-mapper/run.py --grep "(jwt|token|bearer).*verify" --is-regex
   ```

3. **For each endpoint, check:**
   - **Authentication:** Is user identity verified?
   - **Authorization:** Are permissions checked?
   - **Input validation:** 
     * JSON schema validation
     * Type checking
     * Range/length validation
     * Sanitization (SQL injection, XSS)
   - **Rate limiting:** Protection against abuse
   - **CORS policy:** Proper origin restrictions

4. **Analyze validation patterns:**
   ```bash
   python /path/to/code-mapper/run.py --contextual-read "api/users.py:create_user" --show-related-code
   ```
   Look for:
   - Schema validators (Pydantic, Joi, Yup, class-validator)
   - Manual validation (if/else checks)
   - Database-level constraints
   - Missing validation

5. **Security issue classification:**

   🔴 **CRITICAL:**
   - No authentication on sensitive endpoints
   - SQL injection vulnerabilities
   - No input sanitization
   - Hardcoded secrets/API keys

   🟡 **HIGH:**
   - Missing authorization checks
   - Weak password requirements
   - No rate limiting
   - Overly permissive CORS

   🟢 **MEDIUM:**
   - Inconsistent validation
   - Missing field-level validation
   - No request size limits
   - Verbose error messages (info leakage)

6. Generate security audit table:

| Endpoint | Auth | Authz | Validation | Rate Limit | Issues | Risk |
|----------|------|-------|------------|------------|--------|------|
| POST /users | ❌ | ❌ | ⚠️ Partial | ❌ | No auth, weak validation | 🔴 CRITICAL |
| GET /users/{id} | ✅ JWT | ❌ | ✅ | ✅ | Missing authz | 🟡 HIGH |

7. Provide remediation steps using TEMPLATE_API_IMPACT_ANALYSIS.md phases

Output: Security audit with prioritized fixes and code examples
```

---

### Prompt 5: API Performance & Optimization Analysis

```
I need to analyze REST API/GraphQL performance bottlenecks. Please:

1. Run foundation analysis

2. **Identify database query patterns in endpoints:**
   ```bash
   # Find database calls
   python /path/to/code-mapper/run.py --grep "(query|execute|find|get|select).*\(" --is-regex --include-pattern "**/*.{py,js,ts,java,go}"
   ```

3. **For each endpoint, analyze using impact queries:**
   ```bash
   python /path/to/code-mapper/run.py --impact-query "api/users.py:get_users"
   ```
   Trace through to identify:
   - Database queries executed
   - Number of queries (N+1 problem)
   - Joins and subqueries
   - Missing indexes
   - Full table scans

4. **Check caching strategies:**
   - Response caching (Redis, Memcached)
   - Database query caching
   - ETags/conditional requests
   - No caching (performance issue)

5. **Analyze data serialization:**
   - Large payload sizes
   - Unnecessary fields included
   - Missing pagination on lists
   - Inefficient serializers

6. **Performance issue classification:**

   🔴 **HIGH IMPACT:**
   - N+1 queries (database hit per item in loop)
   - Missing database indexes
   - No pagination on large datasets
   - Synchronous long-running tasks
   - No query result caching

   🟡 **MEDIUM IMPACT:**
   - Inefficient serialization
   - Large response payloads
   - Missing request compression
   - No connection pooling

7. **For GraphQL specifically:**
   - Query complexity/depth analysis
   - DataLoader usage
   - Resolver efficiency
   - Over-fetching detection

8. Generate performance optimization roadmap:

| Endpoint | Issue | Impact | Current | Optimized | Effort |
|----------|-------|--------|---------|-----------|--------|
| GET /users | N+1 queries | 🔴 | 1000ms (50 queries) | 50ms (1 query) | Medium |
| Query.posts | No DataLoader | 🔴 | 2000ms | 100ms | Low |

Output: Performance analysis with optimization recommendations using TEMPLATE_API_IMPACT_ANALYSIS.md
```

---

## 💡 Customization Tips

### Placeholders to Replace

When using these prompts, replace:
- `[FILE]` - with actual file path (e.g., `src/api.py`)
- `[SYMBOL]` - with class/function name (e.g., `UserController`)
- `[MODULE/COMPONENT]` - with module name (e.g., `authentication module`)
- `[SPECIFIC FEATURE/WORKFLOW]` - with feature name (e.g., `user login flow`)
- `[TARGET]` - with file:symbol (e.g., `models.py:User`)

### Adjusting Depth

Add these modifiers to prompts as needed:
- "Focus on high-level overview" - less detail, faster
- "Include implementation details" - more depth
- "Show code snippets" - add `--show-related-code`
- "Include all dependencies" - add `--show-all-calls`

### Output Format

Specify desired output format:
- "Create a markdown document"
- "Generate a JSON report"
- "Produce a text summary"
- "Draw a diagram/flowchart"

---

## 🔗 See Also

- [README.md](README.md) - Main documentation
- [USE_CASES.md](USE_CASES.md) - Detailed use case workflows
- [INSTALL.md](INSTALL.md) - Installation instructions
