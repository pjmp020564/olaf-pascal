# Prompt: Testability Analysis (Dependency Injection & Coupling)

**Source:** PROMPTS.md - Testing & Testability Analysis Prompts - Prompt 2

---

## Prompt Text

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

Format: Follow TEMPLATE_API_IMPACT_ANALYSIS.md structure
```

---

## Example Execution

**Target Class:** `FileIntegrityService` in `vscode-extension/src/services/fileIntegrityService.ts`

### Step 1: Contextual Read

```bash
cd /c/Users/ppaccaud/coderepos/genai.olaf/vscode-extension
python /c/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/code-mapper/run.py \
  --contextual-read "src/services/fileIntegrityService.ts:FileIntegrityService" \
  --show-related-code
```

**Found:**
- Class: `FileIntegrityService`
- Dependencies: `crypto`, `fs`, `path`, `glob` (via require)
- Methods: 8 public methods

### Step 2: Examine for Anti-Patterns

**Dependency Injection Analysis:**

❌ **NO DEPENDENCY INJECTION**
```typescript
export class FileIntegrityService {
    async calculateFileIntegrity(filePath: string): Promise<FileIntegrityInfo> {
        const stats = await fs.promises.stat(filePath);  // ❌ Direct fs usage
        const hashes = await this.calculateFileHashes(filePath);
        // ...
    }

    private async calculateFileHashes(filePath: string): Promise<...> {
        const sha256Hash = crypto.createHash('sha256');  // ❌ Direct crypto usage
        const stream = fs.createReadStream(filePath, ...);  // ❌ Direct fs usage
        // ...
    }

    async findFiles(directoryPath: string, patterns?: string[]): Promise<string[]> {
        const glob = require('glob');  // ❌ Direct require in method
        // ...
    }
}
```

**External Dependencies:**
- ❌ Direct filesystem access (`fs.promises.stat`, `fs.createReadStream`)
- ❌ Direct crypto usage (`crypto.createHash`)
- ❌ Direct third-party library (`require('glob')`)
- ❌ No abstraction layer

### Step 3: Score Testability

| Factor | Score | Max | Rationale |
|--------|-------|-----|-----------|
| **Dependency Injection** | 0 | 3 | ❌ No DI - direct use of Node.js modules |
| **Low Coupling** | 1 | 3 | ⚠️ Tightly coupled to `fs`, `crypto`, `glob` |
| **No Global State** | 2 | 2 | ✅ No global state access |
| **Pure Functions** | 1 | 2 | ⚠️ Mix of pure and I/O functions |

**Total Score:** **4/10** - Hard to Test

**Mock Complexity:** 9.0 points (Very complex)
- `fs.promises.stat()` - 2.0 points
- `fs.createReadStream()` - 2.0 points
- `crypto.createHash()` - 1.5 points
- `require('glob')` - 1.0 points
- Stream events (`data`, `end`, `error`) - 2.5 points

### Step 4: Impact Analysis

```bash
python run.py --impact-query "src/services/fileIntegrityService.ts:FileIntegrityService"
```

**Results:**
- **Files that import:** 1 (`enhancedInstallationManager.ts`)
- **Risk Level:** MEDIUM (1 production caller)
- **Refactoring Impact:** LOW-MEDIUM (contained blast radius)

### Step 5: Refactoring Recommendations

**Proposed Solution: Dependency Injection with Interface Abstraction**

**Step 1: Extract Interfaces**
```typescript
// IFileSystem.ts
export interface IFileSystem {
    stat(path: string): Promise<fs.Stats>;
    readFile(path: string): Promise<Buffer>;
    createReadStream(path: string, options?: any): fs.ReadStream;
    readlink(path: string): Promise<string>;
}

// IHashCalculator.ts
export interface IHashCalculator {
    calculateHashes(filePath: string): Promise<{ sha256: string; blake2b256: string }>;
}

// IFileFinder.ts
export interface IFileFinder {
    findFiles(directoryPath: string, patterns?: string[]): Promise<string[]>;
}
```

**Step 2: Refactor with Constructor Injection**
```typescript
export class FileIntegrityService {
    constructor(
        private fileSystem: IFileSystem = new NodeFileSystem(),
        private hashCalculator: IHashCalculator = new CryptoHashCalculator(),
        private fileFinder: IFileFinder = new GlobFileFinder()
    ) {}
    
    async calculateFileIntegrity(filePath: string): Promise<FileIntegrityInfo> {
        const stats = await this.fileSystem.stat(filePath);  // ✅ Injected
        const hashes = await this.hashCalculator.calculateHashes(filePath);  // ✅ Injected
        // ...
    }
}
```

**New Testability Score:** 9/10 (Highly Testable)

### Step 6: Generated Report

**See:** `EXAMPLE_TESTABILITY_ANALYSIS.md`

**Key Outputs:**
1. ❌ **Current State:** No tests, score 4/10, mock complexity 9.0
2. ✅ **Refactored State:** Score 9/10, mock complexity 0.5
3. 📋 **Migration Plan:** 5 files to modify (4 new, 1 refactor)
4. ⚠️ **Risk:** LOW-MEDIUM (backward compatible with default params)
5. ✅ **Recommendation:** PROCEED with refactoring

---

## Mock Complexity Scoring

**Point System:**
- **Standard library:** 0.5 points (easy to mock)
- **Filesystem:** 2.0 points (hard - requires stream/buffer mocks)
- **Network:** 2.0 points (hard - async, error handling)
- **Database:** 2.0 points (hard - complex state)
- **Third-party:** 1.0 points (moderate - depends on API)
- **Internal modules:** 0.5 points (easy if DI), 1.5 points (hard if not)

**Interpretation:**
- **0-3:** Easy to test (minimal mocking)
- **4-7:** Moderate (several mocks needed)
- **8+:** Complex (refactor recommended)

---

## Files Generated

1. **PROMPT_TESTABILITY_ANALYSIS.md** ← This file (the prompt)
2. **EXAMPLE_TESTABILITY_ANALYSIS.md** - Real analysis output
3. **TEMPLATE_TESTABILITY_ANALYSIS.md** - Template for testability reports

---

## Usage Pattern

**When to use this prompt:**
- Before writing tests for existing code
- During code review to assess test coverage gaps
- Refactoring legacy code for better testability
- Evaluating third-party code integration difficulty
- Planning technical debt reduction

**Expected outcome:**
- Testability score (1-10)
- List of anti-patterns with examples
- Mock complexity assessment
- Detailed refactoring recommendations with code examples
- Impact analysis (how many callers affected)
- Before/after comparison
- Migration plan with risk assessment

---

## Related Prompts

- **Prompt 1:** Test Coverage Detection - Find missing test files
- **Prompt 3:** Test File Pairing Checker - Quick check for test existence
- **Prompt 5:** Mock Complexity Analysis - Detailed mocking requirements
