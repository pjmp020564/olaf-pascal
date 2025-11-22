# Examples: Subtle Test Conflicts and Issues

This guidance provides detailed examples of subtle test issues that require semantic understanding to detect.

## Example 1: Semantic Conflict - Different Names, Same Behavior

### Source Code:
```python
def divide(self, a: float, b: float) -> float:
    """Divide a by b"""
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return a / b
```

### Conflicting Tests:

**Test 1 (WRONG):**
```python
def test_division_by_zero_returns_zero():
    """Test that dividing by zero returns 0"""
    calc = Calculator()
    result = calc.divide(10, 0)
    assert result == 0  # WRONG expectation
```

**Test 2 (CORRECT):**
```python
def test_divide_zero_denominator_error():
    """Test that dividing by zero raises error"""
    calc = Calculator()
    with pytest.raises(ZeroDivisionError):
        calc.divide(10, 0)  # CORRECT expectation
```

**Conflict:** Same operation (`divide(10, 0)`), opposite expectations (returns 0 vs raises error).

**Action:**
```json
{
  "issue_type": "semantic_conflict",
  "severity": "critical",
  "tests_involved": ["test_division_by_zero_returns_zero", "test_divide_zero_denominator_error"],
  "description": "Two tests for divide(10, 0) with conflicting expectations",
  "recommendation": "remove_test",
  "details": {
    "test_to_remove": "test_division_by_zero_returns_zero",
    "correct_expectation": "Should raise ZeroDivisionError",
    "reasoning": "Source code explicitly raises ZeroDivisionError for b==0"
  }
}
```

---

## Example 2: Wrong Expected Behavior

### Source Code:
```python
def subtract(self, a: float, b: float) -> float:
    """Subtract b from a (a - b)"""
    return a - b
```

### Buggy Test:
```python
def test_subtract_positive_numbers():
    """Test subtraction with positive numbers"""
    calc = Calculator()
    result = calc.subtract(10, 3)
    assert result == -7  # WRONG: expects 3 - 10, but should be 10 - 3
```

**Issue:** Test expects `3 - 10 = -7` but function signature is `a - b`, so `subtract(10, 3) = 10 - 3 = 7`.

**Action:**
```json
{
  "issue_type": "wrong_expectation",
  "severity": "critical",
  "tests_involved": ["test_subtract_positive_numbers"],
  "description": "Test expects subtract(10, 3) == -7, but correct result is 7",
  "recommendation": "fix_assertion",
  "details": {
    "current_assertion": "assert result == -7",
    "correct_assertion": "assert result == 7",
    "correct_expectation": "subtract(10, 3) should return 10 - 3 = 7",
    "reasoning": "Function docstring says 'Subtract b from a (a - b)'"
  }
}
```

---

## Example 3: Conflicting Assertions Within Same Test

### Test with Internal Conflict:
```python
def test_power_comprehensive():
    """Comprehensive power tests"""
    calc = Calculator()
    
    # Section 1: Basic cases (lines 10-20)
    assert calc.power(2, 3) == 8
    assert calc.power(5, 0) == 1
    
    # Section 2: Negative base (lines 30-40)
    result = calc.power(-2, 0.5)  # Square root of -2
    assert result == 1.41  # Expects abs() conversion
    
    # Section 3: Edge cases (lines 60-70)
    with pytest.raises(ValueError):
        calc.power(-2, 0.5)  # Same operation, expects error!
```

**Conflict:** Line 32 expects `power(-2, 0.5)` to return a value, line 68 expects it to raise ValueError.

**Action:**
```json
{
  "issue_type": "conflicting_assertions",
  "severity": "critical",
  "tests_involved": ["test_power_comprehensive"],
  "description": "Same operation power(-2, 0.5) has two contradictory expectations in one test",
  "recommendation": "split_and_fix",
  "details": {
    "conflicting_lines": [32, 68],
    "operation": "calc.power(-2, 0.5)",
    "expectation_1": "Returns 1.41 (line 32)",
    "expectation_2": "Raises ValueError (line 68)",
    "correct_expectation": "Should raise ValueError (negative base with fractional exponent)",
    "reasoning": "Cannot both return value AND raise exception for same input"
  }
}
```

---

## Example 4: Incomplete Error Handling

### Source Code:
```python
def add(self, a: float, b: float) -> float:
    """Add two numbers"""
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise TypeError("Arguments must be numbers")
    return a + b
```

### Incomplete Test:
```python
def test_add_with_invalid_input():
    """Test adding with invalid input"""
    calc = Calculator()
    result = calc.add("hello", 5)  # No assertion - test just runs
    # Missing: should expect TypeError
```

**Issue:** Test exercises error path but doesn't validate error is raised.

**Action:**
```json
{
  "issue_type": "incomplete_test",
  "severity": "major",
  "tests_involved": ["test_add_with_invalid_input"],
  "description": "Test calls add('hello', 5) but doesn't assert TypeError is raised",
  "recommendation": "add_assertion",
  "details": {
    "missing_assertion": "with pytest.raises(TypeError)",
    "correct_test": "Should wrap call in pytest.raises(TypeError) context manager",
    "reasoning": "Source code raises TypeError for non-numeric arguments"
  }
}
```

---

## Example 5: Bug Documentation vs Correct Behavior

### Conflicting Test Pair:

**Test 1 - Documents Current Bug:**
```python
def test_negative_sqrt_bug():
    """
    Documents current buggy behavior.
    Currently: power(-4, 0.5) converts to abs(-4) = 4, returns 2.0
    Expected: Should raise ValueError
    """
    calc = Calculator()
    result = calc.power(-4, 0.5)
    assert result == 2.0  # Documents bug
    assert "4.0 ^ 0.5" in calc.get_history()[0]  # Confirms abs() conversion
```

**Test 2 - Expects Correct Behavior:**
```python
def test_negative_sqrt_should_fail():
    """Test that negative base with fractional exponent raises error"""
    calc = Calculator()
    with pytest.raises(ValueError):
        calc.power(-4, 0.5)  # Expects error (correct)
```

**Conflict:** Test 1 expects buggy behavior to continue, Test 2 expects correct behavior.

**Action:**
```json
{
  "issue_type": "bug_documentation_conflict",
  "severity": "major",
  "tests_involved": ["test_negative_sqrt_bug", "test_negative_sqrt_should_fail"],
  "description": "Bug documentation test conflicts with correct behavior test",
  "recommendation": "remove_test",
  "details": {
    "test_to_remove": "test_negative_sqrt_bug",
    "test_to_keep": "test_negative_sqrt_should_fail",
    "correct_expectation": "Should raise ValueError for negative base with fractional exponent",
    "reasoning": "Bug documentation tests should be removed once bug is fixed. Keep only test defining correct behavior."
  }
}
```

---

## Detection Patterns Summary

| Pattern | Key Indicators | Action |
|---------|---------------|---------|
| Semantic Conflict | Same inputs, different expectations | Remove test with wrong expectation |
| Wrong Expectation | Assertion contradicts source code logic | Fix assertion |
| Internal Conflict | Same test, contradictory assertions | Split into separate tests or fix |
| Incomplete Test | Missing assertion for error case | Add pytest.raises() |
| Bug Documentation | Test with "bug", "currently", "should be" comments | Remove after bug fixed |

## How to Use This Guidance

1. **Read source code** to understand correct behavior
2. **Find all tests** for each function/method
3. **Compare expectations** across all related tests
4. **Identify contradictions** using patterns above
5. **Generate action items** with clear reasoning
6. **Prioritize by severity** - critical conflicts first
