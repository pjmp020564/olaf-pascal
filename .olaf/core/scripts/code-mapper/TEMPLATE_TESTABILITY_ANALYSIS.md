# Testability Analysis: [CLASS/MODULE NAME]

**Analysis Date:** [DATE]  
**Target File:** `[FILE_PATH]`  
**Target Class/Module:** `[CLASS_NAME]`

---

## 1. Test Coverage Status

### [❌ NO TEST FILE FOUND / ✅ TEST FILE FOUND / ⚠️ PARTIAL COVERAGE]

**Searched patterns:**
- `[pattern1]`
- `[pattern2]`
- `[pattern3]`

**Result:** [Description of test file status]

**Test file location (if found):** `[path/to/test/file]`

---

## 2. Usage & Risk Assessment

### Impact Analysis Results

**Files that import this class:** [N]
- `[file1]` ([production/test] usage)
- `[file2]` ([production/test] usage)

**Usage Risk:** [🔴 HIGH / 🟡 MEDIUM / 🟢 LOW]
- [Reasoning for risk level]
- [Number of dependents]
- [Criticality of functionality]

**Recommendation:** [Create tests / No action needed / Refactor first]

---

## 3. Testability Score: [X]/10 ([Highly Testable / Moderately Testable / Hard to Test])

### Score Breakdown

| Factor | Score | Max | Rationale |
|--------|-------|-----|-----------|
| **Dependency Injection** | [0-3] | 3 | [✅/⚠️/❌ Assessment] |
| **Low Coupling** | [0-3] | 3 | [✅/⚠️/❌ Assessment] |
| **No Global State** | [0-2] | 2 | [✅/⚠️/❌ Assessment] |
| **Pure Functions** | [0-2] | 2 | [✅/⚠️/❌ Assessment] |

**Overall:** [X]/10 - **[Highly Testable / Moderately Testable / Hard to Test]**

---

## 4. Testability Issues Identified

### 🔴 **Issue #1: [ISSUE NAME] ([CRITICAL/HIGH/MEDIUM/LOW])**

**Current Implementation:**
```[language]
[Code snippet showing the issue]
```

**Problems:**
- [Problem 1]
- [Problem 2]
- [Problem 3]

**Impact:** [How this affects testing]

---

### 🟡 **Issue #2: [ISSUE NAME] ([CRITICAL/HIGH/MEDIUM/LOW])**

**Dependencies identified:**

| Dependency | Type | Mock Complexity | Points |
|-----------|------|-----------------|--------|
| `[dependency1]` | [type] | [Easy/Moderate/Hard] | [X.X] |
| `[dependency2]` | [type] | [Easy/Moderate/Hard] | [X.X] |

**Total Mock Complexity:** **[X.X] points** ([Easy/Moderate/Complex])

**Interpretation:**
- [Explanation of complexity score]

---

### 🟢 **Issue #3: [POSITIVE FINDING] (GOOD)**

✅ **Positive:** [What's good about the code]
- [Benefit 1]
- [Benefit 2]

**Impact:** [How this helps testability]

---

## 5. Mock Complexity Detailed Breakdown

### Mocks Required for Full Test Coverage

**Test Scenario:** Test `[method_name]` method

```[language]
// Current code (hard to test)
[Code snippet showing mocking challenges]
```

**Mocks needed:**
1. ✅ Mock `[dependency1]` - [description]
2. ✅ Mock `[dependency2]` - [description]
3. ✅ Mock `[dependency3]` - [description]
4. ✅ [Additional mocks]

**Complexity:** **[HIGH/MEDIUM/LOW]** - [N] different mocks, [description of challenges]

---

## 6. Recommended Refactoring for Testability

### Strategy: [Strategy Name] (e.g., Dependency Injection + Interface Abstraction)

**Step 1: [First Refactoring Step]**

```[language]
// New file: [filepath]
[Code for interfaces/abstractions]
```

**Step 2: [Second Refactoring Step]**

```[language]
// [Description]
[Refactored code]
```

**Step 3: [Third Refactoring Step]**

```[language]
// [Description]
[Final implementation with DI]
```

---

## 7. Testability After Refactoring

### New Testability Score: [X]/10 ([Highly Testable / Moderately Testable / Hard to Test])

| Factor | Before | After | Improvement |
|--------|--------|-------|-------------|
| **Dependency Injection** | [0-3]/3 | [0-3]/3 | [✅/→/❌ Change] |
| **Low Coupling** | [0-3]/3 | [0-3]/3 | [✅/→/❌ Change] |
| **No Global State** | [0-2]/2 | [0-2]/2 | [✅/→/❌ Change] |
| **Pure Functions** | [0-2]/2 | [0-2]/2 | [✅/→/❌ Change] |

**New Score:** [X]/10 - **[Highly Testable / Moderately Testable / Hard to Test]**

---

## 8. Example Test After Refactoring

```[language]
// test/[test_file_path]
[Complete test example showing how to test with mocks after refactoring]
```

---

## 9. Migration Impact Assessment

### Files to Modify

**Core changes:** [N] files
1. Create `[filepath1]` (new)
2. Create `[filepath2]` (new)
3. Refactor `[filepath3]` (modify)

**Callers to update:** [N] file(s)
- `[caller1]`
- `[caller2]`

**Change required in caller:**
```[language]
// Before
[Old usage code]

// After
[New usage code with explanation]
```

**Breaking Change:** [YES / NO]
- [Explanation of breaking changes or backward compatibility]

---

## 10. Risk Assessment

### Refactoring Risk: [LOW / MEDIUM / HIGH]

**Mitigating Factors:**
- ✅ [Factor 1]
- ✅ [Factor 2]
- ✅ [Factor 3]

**Potential Risks:**
- ⚠️ [Risk 1]
- ⚠️ [Risk 2]

### Testing Risk Without Refactoring: [LOW / MEDIUM / HIGH]

**Current state:**
- ❌ [Problem 1]
- ❌ [Problem 2]
- ❌ [Problem 3]

---

## 11. Recommendations

### Priority 1: [IMMEDIATE / NEXT / FUTURE] ([Action Name])

**Action:** [What to do]

**Steps:**
1. [Step 1]
2. [Step 2]
3. [Step 3]

**Timeline:** [Time estimate]
**Risk:** [LOW/MEDIUM/HIGH] ([Rationale])

---

### Priority 2: [IMMEDIATE / NEXT / FUTURE] ([Action Name])

**Action:** [What to do]

**Files to create:**
- `[file1]`
- `[file2]`

**Test coverage goals:**
- ✅ [Coverage goal 1]
- ✅ [Coverage goal 2]
- ✅ [Coverage goal 3]

**Timeline:** [Time estimate]
**Risk:** [LOW/MEDIUM/HIGH] ([Rationale])

---

### Priority 3: [IMMEDIATE / NEXT / FUTURE] ([Action Name])

**Action:** [What to do]

**Purpose:** [Why this is needed]
**Separate from unit tests:** [Yes/No] ([Rationale])

---

## 12. Summary

### Current State
- **Test Coverage:** [❌ NONE / ⚠️ PARTIAL / ✅ GOOD] ([X]%)
- **Testability Score:** [X]/10 ([Hard to test / Moderately testable / Highly testable])
- **Usage Risk:** [HIGH/MEDIUM/LOW] ([N] production callers)
- **Mock Complexity:** [X.X] ([Trivial/Easy/Moderate/Complex/Very complex])

### After Refactoring
- **Testability Score:** [X]/10 ([Hard to test / Moderately testable / Highly testable])
- **Mock Complexity:** [X.X] ([Trivial/Easy/Moderate/Complex])
- **Breaking Change:** [YES/NO] ([Explanation])
- **Files Modified:** [N] ([N] new, [N] updated)

### Decision
[✅ PROCEED / ⚠️ DEFER / ❌ REJECT] with [action]

**Rationale:**
1. [Reason 1]
2. [Reason 2]
3. [Reason 3]

**Next Steps:**
1. [Step 1]
2. [Step 2]
3. [Step 3]

---

## 13. References

- **Contextual Read:** `python run.py --contextual-read "[FILE]:[SYMBOL]" --show-related-code`
- **Impact Analysis:** `python run.py --impact-query "[FILE]:[SYMBOL]"`
- **Prompt Used:** [Prompt name and section]
- **Template:** TEMPLATE_TESTABILITY_ANALYSIS.md
