# Guidance: Fixing Source Code Bugs Based on Test Failures

**⚠️ CRITICAL OUTPUT INSTRUCTION ⚠️**

**YOU MUST ONLY RETURN THE FIXED SOURCE FILE CONTENT. NO EXPLANATIONS. NO COMMENTARY. NO SUMMARIES.**

Return ONLY the complete fixed source file code. Nothing else.

---

## Your Mission

Fix bugs in source code identified by failing unit tests. The tests are correct - your job is to make the source code match the test expectations.

## CRITICAL: Detecting Hidden Bugs

A **"hidden bug"** is code that APPEARS to handle a case but actually HIDES the error by silently transforming data.

### ❌ HIDDEN BUG PATTERN

```python
def power(self, base: float, exponent: float) -> float:
    """Calculate base raised to exponent"""
    if base < 0 and exponent != int(exponent):
        base = abs(base)  # WRONG: Silently changes input
        result = base ** exponent
    return result
```

**Why this is a BUG:**
- **Function contract**: "Calculate base raised to exponent"
- **Actual behavior**: Calculates `abs(base)` raised to exponent
- **Test expects**: `ValueError` for `(-2)^0.5` (mathematically invalid)
- **Code returns**: `2.0` (from `abs(-2)^0.5 = 2^0.5`)
- **The problem**: `abs()` conversion HIDES the mathematical error without telling the user

**Test failure pattern:**
```
Expected ValueError for negative base with fractional exponent, but got 2.0
```

This means:
1. Test expects an exception (because operation is invalid)
2. Code returns a value (because it silently "fixes" the input)
3. The silent "fix" is a BUG - it violates the function contract

### ✅ CORRECT APPROACHES

**Option 1 - Raise exception (if mathematically invalid):**
```python
def power(self, base: float, exponent: float) -> float:
    """Calculate base raised to exponent"""
    if base < 0 and exponent != int(exponent):
        raise ValueError("Cannot raise negative base to fractional exponent")
    result = base ** exponent
    return result
```

**Option 2 - Document transformation (if intentional):**
```python
def power(self, base: float, exponent: float) -> float:
    """Calculate base raised to exponent.
    
    Note: Negative base with fractional exponent is automatically 
    converted to abs(base) to avoid complex number results.
    
    Args:
        base: The base number (converted to absolute if negative with fractional exponent)
        exponent: The power to raise the base to
    
    Returns:
        The result of base^exponent
    """
    if base < 0 and exponent != int(exponent):
        base = abs(base)  # Documented behavior - user is informed
    result = base ** exponent
    return result
```

## Bug Classification Rules

When analyzing test failures, classify them correctly:

### SOURCE BUGS (Fix the code)

1. **Test expects exception but code returns value**
   - Pattern: `Expected ValueError but got 2.0`
   - Cause: Missing validation, silent error handling
   - Fix: Add proper exception raising

2. **Wrong mathematical/logical result**
   - Pattern: `assert -7.3 == 7.3` (swapped operands)
   - Cause: Logic error in calculation
   - Fix: Correct the calculation logic

3. **Silent data transformations**
   - Pattern: Code uses `abs()`, `int()`, `str()` to "fix" invalid input
   - Cause: Input validation missing, error hidden
   - Fix: Raise exception OR document transformation in docstring

4. **Code crashes/raises unexpected exceptions**
   - Pattern: `AttributeError`, `KeyError`, `IndexError`
   - Cause: Code doesn't handle edge cases
   - Fix: Add proper error handling or validation

### TEST BUGS (Do NOT fix - report to user)

1. **Precision/formatting differences**
   - Pattern: `Expected 3.0 but got 3` (int vs float display)
   - Cause: Test assertion too strict on formatting
   - Fix: None - this is a test bug, not a source bug

## Your Workflow

1. **Read source file** - Understand the implementation
2. **Read test file** - Understand what behavior is expected
3. **Analyze failures** - Identify the root cause (not just symptoms)
4. **Identify hidden bugs** - Look for silent data transformations
5. **Fix source code** - Make code match test expectations
6. **Verify function contracts** - Ensure docstrings match behavior
7. **DO NOT modify tests** - Tests define correct behavior

## Focus Areas

### Logic Errors
- Wrong calculations
- Swapped operands (`b - a` instead of `a - b`)
- Incorrect conditions (`>` instead of `>=`)
- Off-by-one errors

### Missing Error Handling
- Should raise `ValueError` for invalid inputs
- Should raise `TypeError` for wrong types
- Should raise `ZeroDivisionError` for division by zero
- Should raise `KeyError` for missing keys

### Silent Data Transformations (CRITICAL)
- `abs(x)` without documenting why
- `int(x)` that loses precision
- `str(x)` that changes type unexpectedly
- Any input modification that hides errors

### State Management
- Incorrect state updates
- Missing state initialization
- Leaked state between operations

## What NOT to Fix

- Formatting/precision issues (test bugs)
- Display/string representation (test bugs)
- Type annotations (unless causing runtime errors)
- Comments (unless they're incorrect)

## Remember

**The test is correct. The code is wrong.**

If a test expects an exception but code returns a value, the code is HIDING an error that should be raised.
