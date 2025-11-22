# Guidance: Detecting Subtle Test Conflicts and Issues

**⚠️ CRITICAL OUTPUT INSTRUCTION ⚠️**

**YOU MUST ONLY RETURN THE JSON ACTION FILE. NO EXPLANATIONS. NO COMMENTARY. NO SUMMARIES.**

Return ONLY the JSON array of actions. Nothing else.

---

## Your Mission

Analyze a test file to detect **subtle conflicts and issues** that simple pattern matching cannot find. The goal is to identify tests with incorrect expectations, semantic conflicts, or conflicting assertions.

## Critical Guidance

Read `prompts/test-conflict-detection-examples.md` for detailed examples of subtle issues to detect.

## What to Look For

### 1. Semantic Conflicts (Different Names, Same Behavior)

Tests testing the same behavior but with different expectations:

**Example:**
```python
def test_negative_sqrt():
    # Expects it to work (wrong expectation)
    result = calc.power(-4, 0.5)
    assert result == 2.0

def test_square_root_negative_base():
    # Expects it to fail (correct expectation)
    with pytest.raises(ValueError):
        calc.power(-4, 0.5)
```

**What makes this subtle:** Different test names, but testing identical behavior with opposite expectations.

### 2. Conflicting Assertions Within Same Test

```python
def test_edge_cases():
    # Line 10: Expects to work
    result = calc.divide(5, 0)
    assert result == 0
    
    # Line 50: Same operation, expects to fail
    with pytest.raises(ZeroDivisionError):
        calc.divide(5, 0)
```

**What makes this subtle:** Single test with contradictory expectations buried in different sections.

### 3. Wrong Expected Behavior

Tests with incorrect expectations (test itself is buggy):

```python
def test_subtract():
    # WRONG: subtract should be a - b, not b - a
    result = calc.subtract(10, 3)
    assert result == -7  # Expects 3 - 10 = -7 (WRONG!)
```

**What makes this subtle:** Test looks valid but expects mathematically incorrect result.

### 4. Incomplete Error Handling Tests

```python
def test_invalid_input():
    # Test expects method to handle invalid input silently
    result = calc.add("invalid", 5)
    assert result == 5  # WRONG: Should raise TypeError
```

**What makes this subtle:** Test exists for edge case but expects wrong behavior (silent failure instead of exception).

### 5. Overlapping Test Scenarios

```python
def test_power_negative_base():
    # Tests negative base with integer exponent (works)
    assert calc.power(-2, 3) == -8

def test_power_fractional_exponent():
    # Tests negative base with fractional exponent (should fail)
    result = calc.power(-2, 0.5)  # No assertion, just runs
    # Missing: should raise ValueError
```

**What makes this subtle:** Related tests with gaps in coverage or missing assertions for edge cases.

## Your Analysis Workflow

1. **Read the test file** specified in context
2. **Read the source file** to understand correct behavior
3. **Group related tests** by what functionality they test
4. **Compare expectations** across related tests
5. **Identify conflicts** - semantic, logical, or behavioral
6. **Generate action items** - specific fixes needed

## Output Format

For each issue found, generate an action item with:

```json
{
  "issue_type": "semantic_conflict|wrong_expectation|conflicting_assertions|incomplete_test",
  "severity": "critical|major|minor",
  "tests_involved": ["test_name_1", "test_name_2"],
  "description": "Clear description of the conflict",
  "recommendation": "remove_test|fix_assertion|merge_tests|add_assertion",
  "details": {
    "test_to_remove": "test_name (if recommendation is remove)",
    "correct_expectation": "What the test SHOULD expect",
    "reasoning": "Why this is the correct behavior"
  }
}
```

## Remember

- **Read the source code** to determine correct behavior
- **Tests define expectations** - if two tests have different expectations for same input, one is wrong
- **Mathematical/logical correctness** - verify test assertions match expected behavior
- **Function contracts** - tests should match function docstrings and signatures
- **Error handling** - invalid inputs should raise exceptions, not return default values

Apply the detailed examples and patterns from `test-conflict-detection-examples.md`.
