# API Change Impact Analysis Template

**This template represents the expected output when an LLM executes the "API Change Planning" prompt from PROMPTS.md**

---

## 📊 API Change Impact Analysis

### Target Symbol
**`[FUNCTION/CLASS/METHOD_NAME]`** in `[FILE_PATH]:[LINE_NUMBER]`

**Current Signature:**
```[language]
[exact current signature from code]
```

---

### 🎯 Impact Summary

| Metric | Count | Risk Level |
|--------|-------|------------|
| **Direct Callers** | [N] files | [🟢 LOW / 🟡 MEDIUM / 🔴 HIGH] |
| **Test Coverage** | [N] test files | [✅ Good / ⚠️ Partial / ❌ None] |
| **Production Callers** | [N] files | [🟢 / 🟡 / 🔴] |
| **Internal Dependencies** | [N] imports/dependencies | [🟢 / 🟡 / 🔴] |
| **Function/Method Calls** | [N] calls | [🟢 / 🟡 / 🔴] |

**Overall Risk Assessment:** [LOW / MEDIUM / HIGH / CRITICAL]

---

### 📍 Callers Analysis

#### Caller 1: `[file_path]:[function_name]()` (Line [N])
- **Type:** [Production / Test / Example / Utility]
- **Risk:** [🟢 LOW / 🟡 MEDIUM / 🔴 HIGH]
- **Usage Pattern:**
  ```[language]
  [actual code snippet showing how it's called]
  ```
- **Critical Notes:**
  - [Key observation about this usage]
  - [Any edge cases or special handling]

#### Caller 2: `[file_path]:[function_name]()` (Line [N])
[repeat structure for each caller...]

---

### 🔍 Current Implementation Analysis

**Function/Method Behavior:**
[Brief description of what the code does - 2-3 sentences]

**Key Implementation Details:**
- **Input Processing:** [How inputs are validated/processed]
- **Core Logic:** [Main algorithmic behavior]
- **Error Handling:** [How errors are managed]
- **Side Effects:** [Any state mutations, I/O, external calls]
- **Resource Management:** [Memory, connections, file handles, etc.]

**Dependencies Used:**
- `[dependency_1]` - [purpose]
- `[dependency_2]` - [purpose]

---

### 💡 Backward Compatibility Analysis

#### Can the change be backward compatible?

**Answer:** [YES / NO / PARTIALLY]

**Reasoning:**
[Detailed explanation of why/why not]

**If YES - Compatibility Strategy:**
```[language]
// Example showing how to maintain compatibility
[code example]
```

**If NO - Breaking Changes:**
- [List each breaking change]
- [Impact of each break]

---

### 🔄 Migration Analysis

#### Total Callers Requiring Updates: [N]

**Caller Update Complexity:**

| File | Function | Complexity | Notes |
|------|----------|------------|-------|
| `[file]` | `[func]` | [TRIVIAL / SIMPLE / MODERATE / COMPLEX] | [specific changes needed] |
| `[file]` | `[func]` | [level] | [notes] |

**Migration Patterns:**

**Pattern 1: [Description]**
```[language]
// Before
[old usage code]

// After
[new usage code]
```

**Pattern 2: [Description]**
```[language]
// Before
[old usage code]

// After
[new usage code]
```

---

### ⚠️ Dangerous Usage Patterns

**Pattern 1: [Description]**
- **Location:** `[file]:[line]`
- **Risk:** [Description of the risk]
- **Mitigation:** [How to handle this in the change]

**Pattern 2: [Description]**
[repeat for each dangerous pattern, or state "None found"]

---

### 🎯 Proposed Change Options

#### Option A: [Descriptive Name]

**Proposed Signature:**
```[language]
[new signature]
```

**Changes Required:**
- [List of modifications to the API]

**Pros:**
- ✅ [Benefit 1]
- ✅ [Benefit 2]

**Cons:**
- ❌ [Drawback 1]
- ❌ [Drawback 2]

**Callers Affected:** [N] files
**Breaking Change:** [YES / NO]
**Implementation Complexity:** [LOW / MEDIUM / HIGH]

---

#### Option B: [Descriptive Name]

[Same structure as Option A]

---

#### Option C: [Descriptive Name]

[Same structure as Option A]

---

### 🏆 Recommended Approach

**Selected Option:** [A / B / C / Hybrid]

**Rationale:**
1. [Primary reason for this choice]
2. [Secondary reason]
3. [Additional supporting reason]

**Trade-offs Accepted:**
- [Trade-off 1 and why it's acceptable]
- [Trade-off 2 and why it's acceptable]

---

### 📋 Deprecation Strategy

**If introducing breaking changes:**

**Step 1: Add New API**
```[language]
// New function/method with desired signature
[code]
```

**Step 2: Deprecate Old API**
```[language]
// Old function/method marked deprecated with wrapper
[code with deprecation marker]
```

**Step 3: Migration Timeline**
- **Immediate:** New API available, old API deprecated
- **Next Phase:** Update all internal callers
- **Final Phase:** Remove deprecated API

**If backward compatible:**
- No deprecation needed
- Direct implementation

---

### 🧪 Testing Requirements

**Existing Tests to Verify:**
- [ ] `[test_file]:[test_name]` - [what it tests]
- [ ] `[test_file]:[test_name]` - [what it tests]

**New Tests Required:**
- [ ] Test new signature with [scenario]
- [ ] Test backward compatibility (if applicable)
- [ ] Test error cases with new behavior
- [ ] Test edge cases: [list specific edge cases]
- [ ] Integration tests with callers: [list critical callers]

**Performance Tests:**
- [ ] Benchmark before/after (ensure no regression)
- [ ] Load test if changes affect throughput
- [ ] Memory profiling if changes affect allocations

---

### 🔍 Code Review Checklist

**Before Implementation:**
- [ ] All callers identified and analyzed
- [ ] Migration strategy documented
- [ ] Breaking changes clearly listed
- [ ] Deprecation plan approved (if needed)

**During Implementation:**
- [ ] New signature implemented correctly
- [ ] All callers updated (if required)
- [ ] Backward compatibility wrapper added (if applicable)
- [ ] Documentation updated (code comments, README, API docs)

**After Implementation:**
- [ ] All existing tests pass
- [ ] New tests added and passing
- [ ] No performance regression
- [ ] Code review completed
- [ ] Integration testing with dependent components

---

### 📊 Impact Metrics

**Code Churn:**
- Files to modify: [N]
- Lines to change: ~[estimate]
- Test files to update: [N]

**Risk Mitigation:**
- Tests coverage: [N] test cases
- Callers analyzed: [N]/[N] (100%)
- Edge cases identified: [N]

**Validation Steps:**
1. Run existing test suite → Expected: All pass
2. Run new test cases → Expected: All pass
3. Check error handling → Expected: [specific outcome]
4. Verify performance → Expected: [specific benchmark]

---

### 🚨 Rollback Plan

**If issues are discovered:**

**Immediate Rollback:**
```[language]
// Revert to original implementation
[original code]
```

**Partial Rollback (if using deprecation):**
- Keep both old and new APIs active
- Fix issues in new API
- Re-enable migration

**Detection Criteria for Rollback:**
- [Metric/error that indicates problem]
- [Threshold for taking action]

---

### 📝 Communication Notes

**For Documentation:**
- Update API reference: [specific sections]
- Update examples: [which examples need changes]
- Add migration guide: [link to guide]

**For Callers/Consumers:**
- **Breaking Change Notice:** [Yes/No]
- **Migration Required:** [Yes/No - with timeline if yes]
- **New Features Available:** [list new capabilities]

---

### ✅ Final Validation Checklist

**Pre-Deployment:**
- [ ] Impact analysis complete and reviewed
- [ ] All callers identified
- [ ] Migration strategy defined
- [ ] Tests written and passing
- [ ] Documentation updated
- [ ] No regressions detected

**Post-Deployment:**
- [ ] Monitor for errors in production callers
- [ ] Verify performance metrics stable
- [ ] Confirm no unexpected side effects
- [ ] Collect feedback from API consumers

---

## Summary

**Change Type:** [Breaking / Non-breaking / Additive]
**Risk Level:** [LOW / MEDIUM / HIGH / CRITICAL]
**Recommended Action:** [Proceed / Proceed with caution / Defer / Reject]

**One-Line Summary:**
[Concise statement of the change impact and recommendation]

**Key Considerations:**
- [Most important factor 1]
- [Most important factor 2]
- [Most important factor 3]

---

**Analysis Generated By:** [LLM Model Name/Version]
**Analysis Date:** [ISO Date]
**Code Mapper Version:** [Version]
**Target Codebase:** [Project Name]
