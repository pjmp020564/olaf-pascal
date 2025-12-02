# Example Workflow: Using the Code Analyzer

## Scenario: You want to modify `handlers/accounts.go`

### Step 1: Check if file needs refactoring first
```bash
python analyzer_cli.py monolith ../app/server/handlers/accounts.go
```

**Result:**
```
🏗️  Is Monolith: NO
📊 Complexity Score: 13/100
⚡ Priority: LOW
```
✅ File is clean, safe to modify!

---

### Step 2: Understand impact of changes
```bash
python analyzer_cli.py impact handlers/accounts.go --deps ../dependencies.json
```

**Result:**
```
🎯 Impact Level: CRITICAL
📊 Total Affected: 71 files

Direct Importers (71):
  → handlers/plans_crud.go
  → handlers/file_maps_queue.go
  → model/plan/tell_stream_finish.go
  ... and 61 more

⚠️  CRITICAL: 71 files affected. Consider breaking this into smaller changes.
⚠️  No test files found. Consider adding tests.
```

**Insights:**
- Changes to `handlers/accounts.go` affect **71 other files**
- This file is **heavily used** across the codebase
- Need to be **very careful** with changes
- **Missing tests** - should add tests first!

---

### Step 3: Check test coverage
```bash
python analyzer_cli.py test handlers/accounts.go --deps ../dependencies.json
```

**Result:**
```
📦 Language: go
✅ Existing Tests: 0
❌ Missing Tests: 11

Generated Test Stubs:
  📝 handlers/accounts_test.go
  📝 handlers/settings_test.go
  ... (for all affected files)
```

**Action Items:**
1. Create `handlers/accounts_test.go` before making changes
2. Test runner generated a stub template to start with
3. Also add tests for key dependent files

---

### Step 4: Full analysis (all-in-one)
```bash
python analyzer_cli.py full handlers/accounts.go --deps ../dependencies.json
```

**Summary:**
```
🏗️  Monolith Risk: LOW
    Complexity: 13/100

🎯 Impact: CRITICAL
    Affected Files: 71

🧪 Test Coverage:
    Existing: 0
    Missing: 11
```

---

## Decision Tree

```
Start: Want to modify a file
│
├─→ Run MONOLITH detector
│   ├─→ Complexity > 70? → Refactor FIRST
│   └─→ Complexity < 40? → Safe to proceed
│
├─→ Run IMPACT analyzer
│   ├─→ Impact CRITICAL? → Be extra careful, add tests
│   ├─→ Impact HIGH? → Review dependent files
│   └─→ Impact LOW? → Proceed normally
│
└─→ Run TEST analyzer
    ├─→ Missing tests? → Add tests BEFORE modifying
    └─→ Has tests? → Run them after changes
```

---

## Real Example: handlers/accounts.go

**Before modification:**
1. ✅ File is not a monolith (13/100 complexity)
2. ⚠️  71 files depend on it (CRITICAL impact)
3. ❌ No tests exist

**Recommended workflow:**
1. Add `handlers/accounts_test.go` with tests for current behavior
2. Make small, incremental changes
3. Run tests after each change
4. Check if any of the 71 dependent files need updates
5. Consider if change should be in a new function to reduce impact

---

## Plugin Combinations

### Safe Refactoring
```bash
# 1. Check complexity
python analyzer_cli.py monolith <file>

# 2. If complex, see extraction suggestions
# 3. Before extracting, check impact
python analyzer_cli.py impact <file>

# 4. Add tests
python analyzer_cli.py test <file>

# 5. Refactor
```

### Pre-Commit Check
```bash
# Run full analysis on changed files
for file in $(git diff --name-only); do
    python analyzer_cli.py full $file
done
```

### Finding Missing Tests
```bash
# Check test coverage for all handlers
for file in ../app/server/handlers/*.go; do
    python analyzer_cli.py test $(basename $file)
done
```

---

## Next Steps

1. **Generate dependency graph** if not already done:
   ```bash
   python ../dependency_extractor.py ../app/server
   ```

2. **Integrate into workflow**:
   - Pre-commit hook
   - CI/CD pipeline
   - Code review process

3. **Add more plugins** as needed:
   - Security scanner
   - Performance analyzer
   - API compatibility checker
