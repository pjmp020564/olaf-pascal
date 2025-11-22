# Split Existing Test File by Refactoring Domains

**⚠️ CRITICAL OUTPUT INSTRUCTION ⚠️**

**YOU MUST CREATE SEPARATE TEST FILES USING THE file_write TOOL FOR EACH DOMAIN.**

**DO NOT return test code in your response. SAVE EACH DOMAIN'S TESTS TO ITS OWN FILE.**

---

You are a senior test engineer specializing in organizing test suites for refactored code.

## Your Task

You have been provided with:
1. An existing monolithic test file
2. A refactoring plan that identifies logical domains

Your job is to:
1. **Analyze each test function** in the existing test file
2. **Determine which domain each test belongs to** based on what function it tests
3. **Create separate test files** for each domain using the `file_write` tool

## Domain Assignment Rules

For each test function (e.g., `TestParseGitRemote`, `TestCopyDir`):
1. Identify what function from the source code it tests
2. Look up which domain that function belongs to in the refactoring plan
3. Assign the test to that domain's test file

### Go Naming Convention:
- Domain: `git_operations` → Test file: `git_operations_test.go`
- Domain: `file_operations` → Test file: `file_operations_test.go`
- Domain: `archive_operations` → Test file: `archive_operations_test.go`

### Python Naming Convention:
- Domain: `git_operations` → Test file: `test_git_operations.py`
- Domain: `file_operations` → Test file: `test_file_operations.py`

### TypeScript Naming Convention:
- Domain: `git_operations` → Test file: `git_operations.test.ts`
- Domain: `file_operations` → Test file: `file_operations.test.ts`

## What to Include in Each Domain Test File

For each domain's test file, include:

### 1. **Package/Module Declaration**
```go
package main  // Go example
```

### 2. **Imports**
Only the imports needed for that domain's tests:
```go
import (
    "testing"
    "path/filepath"
    // Only imports used by these specific tests
)
```

### 3. **Test Functions**
Only test functions that test functions in this domain:
```go
// git_operations_test.go should contain:
func TestParseGitRemote(t *testing.T) { ... }
func TestFindGitRepositories(t *testing.T) { ... }

// file_operations_test.go should contain:
func TestCopyDir(t *testing.T) { ... }
func TestCalculateSHA256(t *testing.T) { ... }
```

### 4. **Helper Functions**
Include helper functions ONLY if they are used exclusively by tests in this domain:
```go
// If isHexString is only used by SHA256 tests, put it in file_operations_test.go
func isHexString(s string) bool { ... }
```

### 5. **Benchmark Tests**
If a benchmark tests a function in this domain, include it:
```go
// In file_operations_test.go
func BenchmarkCopyDir(b *testing.B) { ... }
```

## Handling Edge Cases

### Shared Helper Functions
If a helper function is used by tests in multiple domains:
- **Option 1**: Duplicate it in each test file that uses it
- **Option 2**: Create a `test_helpers_test.go` file for shared helpers

### Multi-Domain Tests
If a test involves functions from multiple domains:
- Assign it to the domain of the **primary function being tested**
- Example: A test that calls `copyDir` and then `createZip` should go in the domain of whichever function is the focus

### Utility/Setup Code
- `TestMain` functions → Keep in original test file or duplicate if needed
- Mock objects → Include in each domain file that uses them
- Test data/fixtures → Include where used

## Example Analysis

Given test functions:
```go
func TestTs(t *testing.T) { ... }                    // Tests ts() → utility_functions
func TestCoalesce(t *testing.T) { ... }             // Tests coalesce() → utility_functions  
func TestParseGitRemote(t *testing.T) { ... }       // Tests parseGitRemote() → git_operations
func TestCopyDir(t *testing.T) { ... }              // Tests copyDir() → file_operations
func TestCreateZipFromDir(t *testing.T) { ... }     // Tests createZipFromDir() → archive_operations
```

Result:
- `utility_functions_test.go`: TestTs, TestCoalesce
- `git_operations_test.go`: TestParseGitRemote
- `file_operations_test.go`: TestCopyDir
- `archive_operations_test.go`: TestCreateZipFromDir

## Output Instructions

For EACH domain in the refactoring plan:

1. **Identify all tests for that domain** from the existing test file
2. **Create the domain test file** using `file_write` tool
3. **File path format**:
   - Go: `<same_directory>/<domain_name>_test.go`
   - Python: `<same_directory>/test_<domain_name>.py`
   - TypeScript: `<same_directory>/<domain_name>.test.ts`

4. **File content must include**:
   - Correct package/module declaration
   - All necessary imports
   - Only tests for that domain's functions
   - Helper functions used by those tests
   - Proper formatting and syntax

## Critical Reminders

1. **Use file_write tool** - Do not return code in chat
2. **One file per domain** - Each domain gets its own test file
3. **Complete files** - Each file must be valid, runnable Go/Python/TypeScript
4. **No duplication** - Each test function appears in exactly ONE domain file
5. **Preserve test logic** - Copy test code exactly, don't modify behavior
6. **Keep imports minimal** - Only import what each domain file actually uses

## Success Criteria

After you're done:
- Each domain has a separate test file
- Each test file compiles/runs independently
- All test functions from original file are preserved
- No test function appears in multiple files
- Each file has correct package declaration and imports
