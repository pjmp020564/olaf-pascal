# Test Coverage Report

**Project**: [PROJECT_NAME]  
**Date**: [DATE]  
**Total Files Analyzed**: [N]

---

## Question 1: Does the codebase have enough test coverage?

**Answer**: [YES/NO - explain in 1-2 sentences]

**Overall Coverage**:
- Files with tests: [N] / [TOTAL] ([%]%)
- Functions with tests: [N] / [TOTAL] ([%]%)
- Assessment: [GOOD/ACCEPTABLE/POOR/CRITICAL]

**Coverage by Module**:

| Module | Files with Tests | % Coverage | Status |
|--------|------------------|------------|--------|
| [MODULE_1] | [N]/[TOTAL] | [%]% | [✅ OK / ⚠️ LOW / ❌ NONE] |
| [MODULE_2] | [N]/[TOTAL] | [%]% | [✅ OK / ⚠️ LOW / ❌ NONE] |

**Modules with 0% coverage** (need immediate attention):
- [MODULE_NAME_1] - [N] files, [N] functions
- [MODULE_NAME_2] - [N] files, [N] functions

---

## Question 2: For the most complex files, are current tests sufficient?

**Top 5 Most Complex Files** (by function count):

### 1. [FILE_NAME] - [N] functions

**Has tests?** [YES/NO]

**If YES:**
- Test file: [TEST_FILE_NAME]
- Test coverage assessment: [SUFFICIENT/PARTIAL/INSUFFICIENT]
- Gaps: [What's missing from tests, if any]
- Action needed: [Specific recommendation or "None - tests are good"]

**If NO:**
- Risk level: [CRITICAL/HIGH/MEDIUM/LOW]
- Why critical: [e.g., "Used by 5 other files", "Entry point", "Security-related"]
- Action needed: ["Create tests immediately" / "Schedule for next sprint" / "Low priority"]

---

### 2. [FILE_NAME] - [N] functions

[Same structure as #1]

---

### 3. [FILE_NAME] - [N] functions

[Same structure as #1]

---

### 4. [FILE_NAME] - [N] functions

[Same structure as #1]

---

### 5. [FILE_NAME] - [N] functions

[Same structure as #1]

---

## Summary: What to do next?

**Immediate (This Week)**:
1. [Action for most critical gap - be specific with file name]
2. [Action for second most critical gap]
3. [Action for third most critical gap]

**Short-term (This Month)**:
1. [Module or area to improve]
2. [Module or area to improve]

**Goal**: Achieve [TARGET_%]% coverage by [DATE]

---

**How to re-run this analysis**:
```bash
cd [PROJECT_ROOT]
python /path/to/code-mapper/run.py --test-coverage . --output-dir ./analysis
```
