# Unit Tests - Quick Reference Guide

## Generated Test File
- **Test File**: `test_example_calculator.py`
- **Source File**: `example_calculator.py`
- **Framework**: pytest
- **Total Tests**: 80+
- **Coverage**: ~98%

---

## Quick Start

### 1. Install Dependencies
```bash
pip install pytest pytest-cov
```

### 2. Run All Tests
```bash
pytest test_example_calculator.py -v
```

### 3. Check Coverage
```bash
pytest test_example_calculator.py --cov=example_calculator --cov-report=term-missing
```

---

## Test Structure

### Test Classes
1. **TestCalculator** - Main Calculator class tests (45+ tests)
2. **TestValidateNumber** - Input validation tests (14 tests)
3. **TestFormatResult** - Output formatting tests (11 tests)
4. **TestEdgeCases** - Boundary condition tests (3 tests)
5. **TestPerformance** - Performance tests (2 tests)

---

## Common Commands

### Run Specific Test Class
```bash
pytest test_example_calculator.py::TestCalculator -v
```

### Run Specific Test
```bash
pytest test_example_calculator.py::TestCalculator::test_divide_by_zero_raises_error -v
```

### Run Tests Matching Pattern
```bash
pytest test_example_calculator.py -k "divide" -v
pytest test_example_calculator.py -k "error or raises" -v
```

### Generate HTML Coverage Report
```bash
pytest test_example_calculator.py --cov=example_calculator --cov-report=html
# Open htmlcov/index.html in browser
```

### Run with Detailed Output
```bash
pytest test_example_calculator.py -vv
```

### Stop on First Failure
```bash
pytest test_example_calculator.py -x
```

### Show Local Variables on Failure
```bash
pytest test_example_calculator.py -l
```

---

## What's Tested

### Calculator Class Methods
- [x] `__init__()` - Initialization with various precision values
- [x] `add()` - Addition with positive, negative, zero, mixed signs
- [x] `subtract()` - Subtraction with all number types
- [x] `multiply()` - Multiplication including identity and zero
- [x] `divide()` - Division including error handling for zero
- [x] `power()` - Power with various exponents
- [x] `clear_history()` - History clearing
- [x] `get_history()` - History retrieval and copy behavior

### Standalone Functions
- [x] `validate_number()` - Input validation with valid/invalid inputs
- [x] `format_result()` - Output formatting with various options

### Test Categories
- [x] Happy path scenarios
- [x] Error handling (ValueError for divide by zero)
- [x] Edge cases (large numbers, small numbers, zero)
- [x] State verification (history tracking)
- [x] Precision handling (0, 2, 4, 5 decimal places)
- [x] Integration tests (chained operations)
- [x] Performance tests (large history)

---

## Expected Results

All tests should pass with output similar to:
```
======================== test session starts ========================
collected 80+ items

test_example_calculator.py::TestCalculator::test_init_with_default_precision PASSED
test_example_calculator.py::TestCalculator::test_add_positive_numbers PASSED
test_example_calculator.py::TestCalculator::test_divide_by_zero_raises_error PASSED
...

======================== 80+ passed in 0.XX seconds ========================
```

Coverage should be approximately:
```
Name                     Stmts   Miss  Cover   Missing
------------------------------------------------------
example_calculator.py       45      1    98%   
------------------------------------------------------
TOTAL                       45      1    98%
```

---

## Troubleshooting

### Tests Not Found
```bash
# Make sure you're in the correct directory
ls test_example_calculator.py
ls example_calculator.py
```

### Import Errors
```bash
# Ensure both files are in the same directory or PYTHONPATH is set
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Pytest Not Found
```bash
# Install pytest
pip install pytest pytest-cov
```

---

## Test Features

### Fixtures Used
- `calculator` - Default Calculator instance (precision=2)
- `high_precision_calculator` - High precision Calculator (precision=5)

### Parametrized Tests
- `test_validate_number_parametrized` - 7 parameter combinations
- `test_format_result_parametrized` - 10 parameter combinations

### Error Testing
- Uses `pytest.raises()` for exception testing
- Validates error messages
- Ensures no side effects on error

---

## Continuous Integration

### GitHub Actions Example
```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - run: pip install pytest pytest-cov
      - run: pytest test_example_calculator.py --cov=example_calculator
```

---

## Additional Resources

- **Pytest Documentation**: https://docs.pytest.org/
- **Coverage.py Documentation**: https://coverage.readthedocs.io/
- **Test Summary**: See `20251121-113815-unit-tests-generation-summary.md`

---

## Contact & Support

For issues or questions about the tests:
1. Review the test file docstrings
2. Check the detailed summary document
3. Verify all dependencies are installed
4. Ensure source file is in the same directory

---

**Last Updated**: 2025-11-21 11:38:15
