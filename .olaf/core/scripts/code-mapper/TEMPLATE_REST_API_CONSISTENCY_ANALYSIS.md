# REST API Consistency & Best Practices Audit

**Analysis Date:** [DATE]  
**Project:** [PROJECT_NAME] ([LANGUAGE] + [FRAMEWORK])  
**Total Public API Endpoints Analyzed:** [N] endpoints  
**Framework:** [FRAMEWORK_NAME]

---

## 1. Endpoint Inventory

### [Resource Group 1] ([N] endpoints)
```
[METHOD]   [PATH]
[METHOD]   [PATH]
```

### [Resource Group 2] ([N] endpoints)
```
[METHOD]   [PATH]
[METHOD]   [PATH]
```

---

## 2. Consistency Issues Identified

### 🔴 **HIGH IMPACT: [Issue Name]**

**Issue:** [Description of the inconsistency]

**Patterns Found:**

| Endpoint | Pattern | Issue |
|----------|---------|-------|
| `[endpoint1]` | **[pattern type]** | [specific problem] |
| `[endpoint2]` | **[pattern type]** | [specific problem] |

**Impact:**
- **[N] endpoints ([%]%)** [impact description]
- [Additional impact point]
- [Additional impact point]

**Affected Functions:** [N] of [Total] ([%]%)

**Severity:** 🔴 **CRITICAL** / **HIGH**

---

### 🟡 **MEDIUM IMPACT: [Issue Name]**

#### Issue 2.1: [Sub-issue Name]

**Pattern:**

| Endpoint | Method | Operation | Should Be |
|----------|--------|-----------|-----------|
| `[endpoint]` | **[METHOD]** | [operation] | [recommended] |

**Analysis:**
- [Analysis point 1]
- [Analysis point 2]
- Recommendation: [specific recommendation]

**Severity:** 🟡 **MEDIUM**

---

### 🟢 **LOW IMPACT: [Issue Name]**

**Observation:**

[Description of the issue]

**Impact:**
- [Impact description]
- [Future consideration]

**Severity:** 🟢 **LOW**

---

## 3. Severity Summary

| Severity | Issue Count | Issues |
|----------|-------------|--------|
| 🔴 **HIGH** | [N] | [List of high-severity issues] |
| 🟡 **MEDIUM** | [N] | [List of medium-severity issues] |
| 🟢 **LOW** | [N] | [List of low-severity issues] |

---

## 4. Canonical Patterns (Recommendations)

### Pattern 1: [Pattern Name]

**Recommended: [Approach]**

**Rationale:**
- [Reason 1]
- [Reason 2]
- [Reason 3]

**Canonical Pattern:**
```[language]
// ❌ BAD (current)
[current bad example]

// ✅ GOOD (recommended)
[recommended example]
```

**Functions to update:**
- ❌ `[old_pattern]` → ✅ `[new_pattern]`
- ❌ `[old_pattern]` → ✅ `[new_pattern]`

---

### Pattern 2: [Pattern Name]

**Recommended: [Approach]**

**Current state:**
- ✅ [What's already good]
- ❌ [What needs fixing]

**Canonical Pattern:**
```[language]
// ✅ ALWAYS DO THIS
[correct example]

// ❌ NEVER DO THIS
[incorrect example]
```

---

## 5. Detailed Impact Analysis for HIGH Impact Issues

### Issue #1: [Issue Name]

#### Current State

**[Description of current implementation]**

```[language]
[Code examples showing current state]
```

#### Proposed Unified API

**Step 1: [Action]**

```[language]
// BEFORE
[old code]

// AFTER
[new code]
```

**Step 2: [Action]**

```[language]
[transition example]
```

#### Impact Assessment

**Files to modify:** [N] files
- `[file1]` ([N] handlers)
- `[file2]` ([N] handlers)

**Callers affected:**
- [Client description] - [N] method updates needed

**Migration complexity:** **MODERATE-HIGH** / **MODERATE** / **LOW**

**Benefits:**
- ✅ [Benefit 1]
- ✅ [Benefit 2]
- ✅ [Benefit 3]

---

### Issue #2: [Issue Name]

#### Current State

**Mixed patterns in [Component]:**
```[language]
// ❌ [Description]
[bad example]

// ✅ [Description]
[good example]
```

#### Proposed Unified Approach

**Step 1: [Action]**

```[language]
[implementation details]
```

**Step 2: [Action]**

```[language]
// BEFORE
[old code]

// AFTER
[new code]
```

#### Impact Assessment

**Files to modify:** ~[N] files

**Migration complexity:** **HIGH** / **MODERATE** / **LOW**

**Benefits:**
- ✅ [Benefit 1]
- ✅ [Benefit 2]

---

## 6. Consistency Improvement Roadmap

### 🚀 Immediate (High Priority)

**Goal:** [Primary goal]

**Tasks:**
1. ✅ [Task 1]
2. ✅ [Task 2]
3. [Task 3]
4. [Task 4]

**Expected outcome:** [Outcome description]

---

### 🔄 Next Phase (Medium Priority)

**Goal:** [Primary goal]

**Tasks:**
1. ✅ [Task 1]
2. ✅ [Task 2]
3. ✅ [Task 3]
4. [Task 4]

**Expected outcome:** [Outcome description]

---

### 🎨 Final Phase (Low Priority)

**Goal:** [Primary goal]

**Tasks:**
1. [Task 1]
2. [Task 2]
3. [Task 3]
4. [Task 4]

**Expected outcome:** [Outcome description]

---

## 7. Risk Assessment

### Overall Risk: **MEDIUM-HIGH** / **MEDIUM** / **LOW**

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
3. [Rollback step 3]

---

## 8. Summary

### Current State
- **[N] public API endpoints** across [resource types]
- **Framework:** [FRAMEWORK]
- **[N] CRITICAL inconsistencies:** [List]
- **[N] MEDIUM inconsistencies:** [List]
- **[N] LOW inconsistencies:** [List]

### Recommended Actions

| Priority | Action | Impact |
|----------|--------|--------|
| 🔴 **IMMEDIATE** | [Action] | [Impact description] |
| 🟡 **NEXT** | [Action] | [Impact description] |
| 🟢 **FUTURE** | [Action] | [Impact description] |

### Expected Benefits
- ✅ **[X]% improvement** in [metric]
- ✅ [Benefit 1]
- ✅ [Benefit 2]
- ✅ [Benefit 3]

### Decision
**✅ PROCEED** / **⚠️ DEFER** / **❌ REJECT** with [action]

**Next Steps:**
1. [Step 1]
2. [Step 2]
3. [Step 3]

---

## 9. References

- **Foundation Analysis:** `analysis/CODE_MAP.md`, `analysis/STRUCTURAL_FILES.md`
- **Routes Definition:** `[path/to/routes/file]`
- **Handler Analysis:**
  - `[path/to/handler1]:[HandlerName]`
  - `[path/to/handler2]:[HandlerName]`
- **Template:** TEMPLATE_API_CONSISTENCY_ANALYSIS.md
