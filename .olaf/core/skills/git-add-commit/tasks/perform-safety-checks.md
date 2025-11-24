---
task_id: "perform-safety-checks"
task_name: "Perform Safety Checks"
dependencies: ["context.files_for_commit", "context.skip_safety_checks"]
conditions: []
---

# Perform Safety Checks

## Input Context
**Required Context Variables**: 
- `context.files_for_commit`: Array of files to commit
- `context.skip_safety_checks`: Boolean (default: false)
**Required Files**: None
**Required Tools**: File system access for size checking

## Task Instructions

### Safety Validation

1. **Check if Safety Checks Skipped**:
   - If `context.skip_safety_checks` is true:
     - Skip all checks
     - Set `proceed_with_commit` to true
     - Exit task

2. **Check File Sizes**:
   - For each file in `files_for_commit`:
     - Get file size in bytes
     - If > 10MB (10,485,760 bytes):
       - Add to large_files list
       - Generate warning

3. **Check for Sensitive Data Patterns**:
   Scan file contents for:
   - API keys: Patterns like `API_KEY`, `APIKEY`, long alphanumeric strings
   - Passwords: `PASSWORD`, `PASSWD`, `PWD` with values
   - Tokens: `TOKEN`, `SECRET`, `PRIVATE_KEY`
   - Connection strings: `mongodb://`, `postgres://`, `mysql://`
   - AWS credentials: `AKIA[0-9A-Z]{16}`
   - Private keys: `-----BEGIN PRIVATE KEY-----`
   
   **Note**: Only warn, don't block (could be false positives)

4. **Generate Warnings**:
   ```
   ⚠️  SAFETY WARNINGS
   ═══════════════════
   
   Large Files Detected:
   - file1.bin (15.2 MB)
   - file2.zip (12.8 MB)
   
   Potential Sensitive Data:
   - config.json contains "API_KEY" pattern
   - .env contains "DATABASE_URL" pattern
   
   Recommendations:
   - Use .gitignore for large binary files
   - Use environment variables for secrets
   - Consider using Git LFS for large files
   ```

5. **User Decision** (if warnings exist):
   ```
   Continue with commit? (y/n)
   - y: Proceed despite warnings
   - n: Cancel commit to review
   ```

6. **No Warnings Path**:
   - If no issues found, silently proceed
   - Set `proceed_with_commit` to true

## Output Requirements

**State Updates**:
- `context.safety_warnings`: Array of warning objects
  ```json
  [
    {
      "type": "large-file",
      "file": "file.bin",
      "size_mb": 15.2
    },
    {
      "type": "sensitive-data",
      "file": "config.json",
      "pattern": "API_KEY"
    }
  ]
  ```
- `context.large_files_count`: Number of large files
- `context.sensitive_patterns_count`: Number of sensitive data warnings
- `context.proceed_with_commit`: Boolean (user decision or auto-true)
- `context.safety_check_passed`: Boolean (no warnings found)
- `task_status.perform-safety-checks`: "completed"

**Files Created**: None

**Context Passed to Next Tasks**:
- `proceed_with_commit` determines if git operations execute
- If false, next task should skip execution
