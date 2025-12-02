# API Consistency Analysis

**Analysis Date:** [DATE]  
**Target Modules:** `[MODULE1]`, `[MODULE2]`, `[MODULE3]`  
**Total Public APIs Analyzed:** [N] functions

---

## 1. Extracted Public Function Signatures

### Module: `[MODULE_NAME]`

```[language]
// [file1]
[function signature 1]
[function signature 2]

// [file2]
[function signature 3]
```

### Module: `[MODULE_NAME_2]`

```[language]
[function signatures]
```

---

## 2. Consistency Issues Identified

### 🔴 **HIGH IMPACT: [Issue Name]**

**Issue:** [Description of the inconsistency]

**Patterns Found:**

| Function | Pattern | Parameters |
|----------|---------|------------|
| `[function1]` | [pattern type] | [parameters] |
| `[function2]` | [pattern type] | [parameters] |
| `[function3]` | [pattern type] | [parameters] |

**Impact:**
- [Impact description]
- [Confusion/error-prone details]
- [Usage statistics]

**Affected Functions:** [N] of [Total] ([%]%)

**Severity:** 🔴 **CRITICAL / HIGH**

---

### 🟡 **MEDIUM IMPACT: [Issue Name]**

#### Issue 2.1: [Sub-issue Name]

**Pattern:**

| Function | [Aspect] | [Meaning] |
|----------|---------|-----------|
| `[function1]` | **[value1]** | [description] |
| `[function2]` | **[value2]** | [description] |
| `[function3]` | **[value3]** | [description] |

**Analysis:**
- [Analysis point 1]
- [Analysis point 2]
- [Recommendation]

**Severity:** 🟡 **MEDIUM**

---

### 🟢 **LOW IMPACT: [Issue Name]**

#### Issue 3.1: [Sub-issue Name]

**Observation:**

```[language]
// Pattern A:
[code example]

// Pattern B:
[code example]
```

**Impact:** [Minor - description]

**Severity:** 🟢 **LOW**

---

## 3. Severity Summary

| Severity | Issue Count | Issues |
|----------|-------------|--------|
| 🔴 **HIGH** | [N] | [List of issues] |
| 🟡 **MEDIUM** | [N] | [List of issues] |
| 🟢 **LOW** | [N] | [List of issues] |

---

## 4. Canonical Patterns (Recommendations)

### Pattern 1: [Pattern Name]

**Recommended: [Approach]**

**Rationale:**
- [Reason 1]
- [Reason 2]
- [Reason 3]

**Canonical Type/Pattern:**
```[language]
[Code showing recommended pattern]
```

**Functions to update:**
- ❌ `[old_function]` → ✅ `[new_function]`
- ❌ `[old_function]` → ✅ `[new_function]`

---

### Pattern 2: [Pattern Name]

**Recommended: [Approach]**

**Current state:**
- `[function1]` ✅ Already uses `[pattern]`
- `[function2]` ❌ Should be `[new_pattern]`

**Recommendation:** 
- [Specific recommendation]

---

## 5. Detailed Impact Analysis for HIGH Impact Issues

### Issue #1: [Issue Name]

#### Current State

**Functions using [pattern A] ([N]):**
```[language]
[List of functions with signatures]
```

**Functions using [pattern B] ([N]):**
```[language]
[List of functions with signatures]
```

#### Proposed Unified API

**Step 1: [Action]**

```[language]
// [Description]
[Code for unified pattern]
```

**Step 2: [Action]**

```[language]
// BEFORE
[old code]

// AFTER
[new code]
```

#### Impact Assessment

**Files to modify:** [N]
- `[file1]` ([description])
- `[file2]` ([description])

**Callers affected:**
- Run impact queries for each function to identify all callers

**Migration complexity:** [MODERATE-HIGH / MODERATE / LOW]
- [Description]

**Benefits:**
- ✅ [Benefit 1]
- ✅ [Benefit 2]
- ✅ [Benefit 3]

#### Example: Before/After Caller Code

**Before:**
```[language]
// [Description]
[old usage code]
```

**After:**
```[language]
// [Description]
[new usage code with improvements highlighted]
```

---

## 6. Consistency Improvement Roadmap

### 🚀 Immediate (High Priority)

**Goal:** Fix HIGH impact inconsistencies

**Tasks:**
1. ✅ [Task 1]
   - [Details]
   - [Files to modify]
   
2. Run impact queries for each changed function:
   ```bash
   python run.py --impact-query "[FILE]:[FUNCTION]"
   ```

3. [Task 3]

**Expected outcome:** [Description]

---

### 🔄 Next Phase (Medium Priority)

**Goal:** Fix MEDIUM impact inconsistencies

**Tasks:**
1. ✅ [Task 1]
2. ✅ [Task 2]
3. ✅ [Task 3]

**Expected outcome:** [Description]

---

### 🎨 Final Phase (Low Priority)

**Goal:** Polish remaining inconsistencies

**Tasks:**
1. [Task 1]
2. [Task 2]

**Expected outcome:** [Description]

---

## 7. Risk Assessment

### Overall Risk: [MEDIUM-HIGH / MEDIUM / LOW]

**Mitigating Factors:**
- ✅ [Factor 1]
- ✅ [Factor 2]
- ✅ [Factor 3]

**Potential Risks:**
- ⚠️ [Risk 1]
- ⚠️ [Risk 2]

**Rollback Plan:**
1. [Rollback step 1]
2. [Rollback step 2]
```[language]
// [Deprecation wrapper example]
[code]
```

---

## 8. Summary

### Current State
- **[N] public APIs analyzed** across [N] packages
- **[N] CRITICAL inconsistency:** [Description]
- **[N] MEDIUM inconsistencies:** [List]
- **[N] LOW inconsistencies:** [List]

### Recommended Actions

| Priority | Action | Impact |
|----------|--------|--------|
| 🔴 **IMMEDIATE** | [Action] | [N] functions, [N] files |
| 🟡 **NEXT** | [Action] | [N] functions |
| 🟢 **FUTURE** | [Action] | [N] functions |

### Expected Benefits
- ✅ **[X]% reduction** in API inconsistencies
- ✅ **[Benefit]** ([description])
- ✅ **[Benefit]** ([description])
- ✅ **[Benefit]** ([description])

### Decision
[✅ PROCEED / ⚠️ DEFER / ❌ REJECT] with [phase] ([action])

**Next Steps:**
1. [Step 1]
2. [Step 2]
3. [Step 3]

---

## 9. References

- **Foundation Analysis:** `analysis/CODE_MAP.md`
- **Impact Analysis:** [Commands used]
- **Template:** TEMPLATE_API_IMPACT_ANALYSIS.md
- **Related:** [Related analysis documents]
