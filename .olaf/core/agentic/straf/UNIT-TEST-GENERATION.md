# Unit Test Generation with OLAF STRAF

Automated unit test generation using the STRAF agent with intelligent code analysis.

## Overview

The STRAF agent can now generate comprehensive unit tests for Python code files by:
1. **Analyzing code structure** using `analyze_code_structure` tool
2. **Reading specific functions/classes** using `read_code_symbol` tool
3. **Generating tests** following best practices and standards
4. **Validating and running** the generated tests

## Two Pipelines for Different Use Cases

### Pipeline 1: Fix Test Assertions (`generate_and_validate_tests.py`)
**Use when**: Tests have wrong expectations (test bugs)
- Generates tests
- Runs tests
- **Fixes test assertions** to match actual code behavior
- Use for: formatting issues, precision errors, wrong expectations

### Pipeline 2: Fix Source Code (`tdd_fix_source_bugs.py`)
**Use when**: Code has real bugs (source bugs)
- Generates tests
- Runs tests
- **Fixes source code** to pass the tests
- Use for: logic errors, missing error handling, wrong calculations

## Quick Start

### Pipeline 1: Generate & Validate Tests (Fix Test Bugs)

```bash
cd .olaf/core/agentic/straf

# Generate tests only
python generate_and_validate_tests.py example_calculator.py

# Generate + auto-fix test assertions
python generate_and_validate_tests.py example_calculator.py --auto-fix

# With coverage reporting
python generate_and_validate_tests.py example_calculator.py --auto-fix
```

### Pipeline 2: TDD Workflow (Fix Source Bugs)

```bash
# Generate tests and fix source code bugs
python tdd_fix_source_bugs.py example_calculator.py

# Skip test generation (use existing tests)
python tdd_fix_source_bugs.py example_calculator.py --skip-test-gen

# More fix iterations
python tdd_fix_source_bugs.py example_calculator.py --max-iterations 5
```

### Manual Generation (Using STRAF Agent Directly)

```bash
python olaf_strands_agent.py \
  --prompt "prompts/generate-unit-tests-python.md" \
  --context "Generate unit tests for example_calculator.py" \
  --aws-profile bedrock \
  --tool-mode auto
```

## Files and Configuration

### Prompts
- **`prompts/generate-unit-tests-python.md`** - Main prompt for test generation
  - Includes testing principles
  - DO/DON'T guidelines
  - Code quality standards
  - Testing patterns and examples

### Configuration
- **`config/unit-testing-standards.md`** - Comprehensive testing standards
  - Framework selection (pytest)
  - File organization
  - Coverage requirements
  - Mocking strategies
  - Performance guidelines

### Scripts
- **`generate_and_validate_tests.py`** - Test generation + validation pipeline
  - Generates tests using STRAF agent
  - Validates syntax
  - Installs dependencies
  - Runs tests with coverage
  - **Auto-fixes test assertions** (optional)

- **`tdd_fix_source_bugs.py`** - TDD pipeline for fixing source code
  - Generates tests
  - Runs tests to find bugs
  - Analyzes failures (test bugs vs source bugs)
  - **Auto-fixes source code bugs**
  - Iterates until tests pass

## Testing Principles

### ✅ DO Test
- Public methods with business logic
- Functions with complex logic
- Error handling and exceptions
- Edge cases and boundaries
- Data validation
- State changes

### ❌ DON'T Test
- Simple getters/setters
- Trivial pass-through methods
- Private methods (test through public API)
- Constants and enums
- Auto-generated code

## Workflow Examples

### Example 1: Simple File (< 500 lines)

```bash
# Generate and run tests
python generate_and_validate_tests.py calculator.py

# Output will include:
# 1. Test generation progress
# 2. Syntax validation
# 3. Test execution results
# 4. Coverage report
```

### Example 2: Large File (> 500 lines)

The agent will automatically:
1. Use `analyze_code_structure` to get an overview
2. Use `read_code_symbol` to read specific functions/classes
3. Generate focused tests for each component

```bash
python generate_and_validate_tests.py large_module.py --output-dir ./tests
```

### Example 3: Code Review Workflow

For a comprehensive review including tests:

```bash
# Step 1: Security review
python olaf_strands_agent.py \
  --prompt "prompts/security-review-python.md" \
  --context "Security review of mymodule.py" \
  --aws-profile bedrock

# Step 2: Generate unit tests
python generate_and_validate_tests.py mymodule.py

# Step 3: Review test coverage
pytest tests/test_mymodule.py --cov=. --cov-report=html
```

## Generated Test Structure

Tests follow pytest conventions:

```python
"""
Unit tests for module_name.py

Tests cover:
- ClassName initialization and methods
- function_name with various inputs
- error_handler with different exception types
"""

import pytest
from unittest.mock import Mock, patch
from module_name import ClassName, function_name


class TestClassName:
    """Tests for ClassName"""
    
    @pytest.fixture
    def instance(self):
        return ClassName(test_config)
    
    def test_method_happy_path(self, instance):
        result = instance.method(valid_input)
        assert result.success is True
    
    def test_method_with_invalid_input(self, instance):
        with pytest.raises(ValueError):
            instance.method(invalid_input)


def test_function_name_valid_input():
    result = function_name("valid")
    assert result == expected


@pytest.mark.parametrize("input,expected", [
    ("a", "A"),
    ("b", "B"),
])
def test_function_name_parametrized(input, expected):
    assert function_name(input) == expected


# Coverage Summary:
# Tested: ClassName.__init__, ClassName.method, function_name
# Skipped: ClassName.simple_getter (trivial)
# Estimated coverage: 85%
```

## Command-Line Options

### generate_and_validate_tests.py (Fix Test Bugs)

```bash
python generate_and_validate_tests.py <file> [options]

Arguments:
  file                    Python file to generate tests for

Options:
  --output-dir DIR        Directory to save tests (default: current)
  --aws-profile PROF      AWS profile (default: bedrock)
  --skip-validation       Skip syntax validation
  --skip-run             Skip running tests
  --no-coverage          Skip coverage reporting
  --auto-fix             Auto-fix failing test assertions
  --max-fix-iterations N  Max fix attempts (default: 2)
```

### tdd_fix_source_bugs.py (Fix Source Bugs)

```bash
python tdd_fix_source_bugs.py <file> [options]

Arguments:
  file                      Source file to test and fix

Options:
  --output-dir DIR          Directory for test files
  --aws-profile PROF        AWS profile (default: bedrock)
  --max-iterations N        Max fix iterations (default: 3)
  --skip-test-gen          Skip test generation
  --coverage-threshold PCT  Min coverage % (default: 80)
```

## Coverage Requirements

- **Minimum**: 80% code coverage
- **Target**: 90%+ code coverage
- **Exclusions**: Getters, setters, debug code

Coverage is measured using `pytest-cov`:

```bash
pytest tests/ --cov=src --cov-report=html
# View report in htmlcov/index.html
```

## Integration with CI/CD

Add to your GitHub Actions workflow:

```yaml
- name: Generate and Run Tests
  run: |
    cd .olaf/core/agentic/straf
    python generate_and_validate_tests.py ../../src/module.py
    
- name: Upload Coverage
  uses: codecov/codecov-action@v3
  with:
    file: ./coverage.xml
```

## Troubleshooting

### Issue: Tests fail to run
**Solution**: Ensure pytest is installed:
```bash
pip install pytest pytest-mock pytest-cov
```

### Issue: Import errors in tests
**Solution**: Make sure source module is in Python path:
```bash
export PYTHONPATH="${PYTHONPATH}:./src"
```

### Issue: Tests timeout
**Solution**: Increase timeout:
```bash
python olaf_strands_agent.py ... --timeout 1200
```

### Issue: Coverage too low
**Solution**: Review the prompt to focus on more functions:
- Check coverage report to see what's missing
- Update test generation prompt if needed
- Generate additional tests for specific functions

## Best Practices

1. **Start Small**: Test with simple files first
2. **Review Generated Tests**: Always review before committing
3. **Customize Prompt**: Modify prompt for project-specific needs
4. **Use Markers**: Tag slow tests with `@pytest.mark.slow`
5. **Mock External Dependencies**: Don't test external APIs
6. **Keep Tests Fast**: Each test should run < 100ms

## Examples

### Example Test File Generated

See `example_calculator.py` for a sample module and the tests that would be generated for it.

Expected test coverage:
- Calculator class: All public methods
- validate_number function: Valid and invalid inputs
- format_result function: Various formatting scenarios
- Edge cases: Division by zero, boundary values
- Estimated coverage: ~90%

## Further Reading

- [pytest Documentation](https://docs.pytest.org/)
- [Testing Best Practices](https://docs.python-guide.org/writing/tests/)
- [Unit Testing Standards](config/unit-testing-standards.md)
