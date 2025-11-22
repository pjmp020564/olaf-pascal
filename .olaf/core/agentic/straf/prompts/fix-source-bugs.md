# Fix Source Code Bugs Based on Test Failures

## ⚠️ MANDATORY FIRST STEP ⚠️

**BEFORE doing anything else, you MUST:**

```
file_read("prompts/fix-source-bugs-guidance.md", mode="view")
```

This guidance file is **CRITICAL** - it contains the rules for:
- Distinguishing SOURCE BUGS from TEST BUGS
- Detecting HIDDEN BUGS (silent transformations)
- Applying correct classification patterns

**DO NOT proceed without reading this file first!**

---

## Your Goal

Analyze test failures to determine if they indicate REAL bugs in the source code, then fix those bugs.

## Step 2: Analyze the Failures

1. **Read the source file** specified in the context
2. **Read the test file** specified in the context  
3. **Examine each test failure** provided in the context
4. **Apply the classification rules** from the guidance file you just read

## Step 3: Fix Real Source Bugs

If you identify REAL source bugs (not test bugs):

1. **Fix ONLY the source code** - do NOT modify test expectations
2. **Follow the fix patterns** described in the guidance file
3. **Pay special attention to hidden bugs**:
   - Test expects exception but code returns value → Add exception raising
   - Code silently transforms data (abs(), int(), etc.) → Raise exception or document the transformation

## Remember

- **The tests are CORRECT** - they define expected behavior
- **The source code may be WRONG** - it needs to match the tests
- **The guidance file rules are mandatory** - follow them precisely
- **DO NOT fix test bugs** - only fix source bugs
