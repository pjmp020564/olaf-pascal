# Unit Testing Configuration for OLAF STRAF Projects

## Testing Framework Selection

### Python Projects
**Primary Framework**: `pytest`
- Version: >= 7.0.0
- Plugins:
  - `pytest-mock` - Enhanced mocking support
  - `pytest-cov` - Code coverage reporting
  - `pytest-asyncio` - Async test support
  - `pytest-timeout` - Test timeout control

**Installation**:
```bash
pip install pytest pytest-mock pytest-cov pytest-asyncio pytest-timeout
```

### Alternative Frameworks (by project type)
- **unittest**: For projects requiring no external dependencies
- **nose2**: For legacy projects (deprecated, migrate to pytest)

## File Organization

### Directory Structure
```
project/
├── src/
│   ├── module1.py
│   └── module2.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Shared fixtures
│   ├── test_module1.py
│   └── test_module2.py
└── pytest.ini               # Pytest configuration
```

### Naming Conventions
- Test files: `test_<module_name>.py`
- Test classes: `Test<ClassName>`
- Test functions: `test_<function_name>_<scenario>`
- Test fixtures: Descriptive names (e.g., `sample_data`, `mock_client`)

## Test Execution

### Running Tests
```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_module.py

# Run specific test function
pytest tests/test_module.py::test_function_name

# Run tests matching a pattern
pytest -k "test_validation"

# Run with markers
pytest -m "slow"
pytest -m "not slow"
```

### Coverage Requirements
- **Minimum coverage**: 80%
- **Target coverage**: 90%+
- **Exclude from coverage**:
  - Simple getters/setters
  - `__repr__`, `__str__` methods
  - Debug/logging code
  - External library wrappers

## Testing Principles (What to Test)

### ✅ DO Test
1. **Business Logic**
   - Core algorithms and calculations
   - Data transformations
   - Decision logic

2. **Edge Cases**
   - Empty inputs
   - None/null values
   - Boundary values (min/max)
   - Large datasets

3. **Error Handling**
   - Exception raising
   - Error recovery
   - Validation failures

4. **State Changes**
   - Object initialization
   - State transitions
   - Side effects

5. **Integration Points**
   - External API calls (mocked)
   - File I/O operations (mocked)
   - Database operations (mocked)

### ❌ DON'T Test
1. **Trivial Code**
   - Simple getters/setters without logic
   - Pass-through methods
   - Direct attribute access

2. **External Libraries**
   - Third-party library behavior
   - Standard library functions

3. **Framework Code**
   - ORM model definitions
   - Configuration files
   - Auto-generated code

4. **Private Implementation**
   - Private methods (test through public API)
   - Internal helpers (unless complex)

## Mocking Strategy

### When to Mock
- External API calls
- File system operations
- Database queries
- Network requests
- System calls (subprocess, os operations)
- Time-dependent operations (datetime.now())
- Random number generation

### Mocking Tools
```python
from unittest.mock import Mock, MagicMock, patch, call

# Function mocking
@patch('module.function_name')
def test_with_mock(mock_function):
    mock_function.return_value = "mocked"
    
# Object mocking
mock_obj = Mock()
mock_obj.method.return_value = "result"

# Context manager mocking
with patch('module.ClassName') as MockClass:
    MockClass.return_value.method.return_value = "result"
```

## Test Data Management

### Fixtures for Test Data
```python
# conftest.py
import pytest

@pytest.fixture
def sample_user():
    return {
        'id': 1,
        'name': 'Test User',
        'email': 'test@example.com'
    }

@pytest.fixture
def temp_directory(tmp_path):
    """Provides a temporary directory for test files"""
    return tmp_path

@pytest.fixture(scope='session')
def database_connection():
    """Session-scoped fixture for expensive setup"""
    conn = create_test_database()
    yield conn
    conn.close()
```

### Parametrized Tests
```python
@pytest.mark.parametrize("input,expected", [
    (1, 2),
    (2, 4),
    (3, 6),
    (0, 0),
    (-1, -2),
])
def test_double(input, expected):
    assert double(input) == expected
```

## Test Markers

### Standard Markers
```python
@pytest.mark.slow           # Tests that take > 1 second
@pytest.mark.integration    # Integration tests
@pytest.mark.unit          # Unit tests (default)
@pytest.mark.smoke         # Critical smoke tests
@pytest.mark.skip          # Skip this test
@pytest.mark.skipif        # Conditional skip
@pytest.mark.xfail         # Expected to fail
```

### pytest.ini Configuration
```ini
[pytest]
markers =
    slow: marks tests as slow (deselect with '-m "not slow"')
    integration: marks tests as integration tests
    smoke: marks tests as smoke tests
    unit: marks tests as unit tests

testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*

addopts = 
    -v
    --strict-markers
    --tb=short
    --cov-report=term-missing
```

## Assertion Best Practices

### Good Assertions
```python
# Descriptive assertion messages
assert result.status == 'success', f"Expected success, got {result.status}"

# Multiple specific assertions
assert response.status_code == 200
assert 'data' in response.json()
assert len(response.json()['data']) > 0

# Use pytest.approx for floats
assert result == pytest.approx(3.14159, rel=1e-5)

# Check exception messages
with pytest.raises(ValueError, match="Invalid input"):
    function(bad_input)
```

### Avoid
```python
# Vague assertions
assert result  # What does this test?

# Too many assertions in one test
assert a and b and c and d and e  # Split into separate tests

# Testing implementation details
assert obj._private_method() == value  # Test public API instead
```

## Performance Guidelines

### Test Execution Time
- Individual test: < 100ms (fast)
- Individual test: < 1s (acceptable)
- Individual test: > 1s (mark as @pytest.mark.slow)

### Optimization Tips
1. Use fixtures with appropriate scope (function, class, module, session)
2. Mock expensive operations (I/O, network, database)
3. Use `pytest-xdist` for parallel execution
4. Cache expensive computations in session fixtures

## Continuous Integration

### CI Pipeline Requirements
```yaml
# Example GitHub Actions
- name: Run tests
  run: |
    pytest --cov=src --cov-report=xml --cov-report=term
    
- name: Upload coverage
  uses: codecov/codecov-action@v3
  with:
    file: ./coverage.xml
```

### Quality Gates
- All tests must pass
- Coverage must be >= 80%
- No critical security issues
- No linting errors

## Documentation Requirements

### Test Docstrings
```python
def test_complex_scenario():
    """
    Test that the system correctly handles a complex scenario.
    
    Scenario:
    1. User submits form with partial data
    2. System validates and requests missing fields
    3. User completes form
    4. System processes successfully
    
    This test verifies the multi-step validation workflow.
    """
    # Test implementation
```

## Common Testing Patterns

### Testing Exceptions
```python
def test_raises_value_error():
    with pytest.raises(ValueError):
        function_that_fails()

def test_exception_message():
    with pytest.raises(ValueError, match="Expected error message"):
        function_that_fails()
```

### Testing File Operations
```python
def test_file_write(tmp_path):
    test_file = tmp_path / "output.txt"
    write_function(str(test_file), "content")
    assert test_file.read_text() == "content"
```

### Testing Async Functions
```python
@pytest.mark.asyncio
async def test_async_operation():
    result = await async_function()
    assert result.is_complete
```

### Testing Class State
```python
class TestStatefulClass:
    def test_initialization(self):
        obj = MyClass()
        assert obj.state == 'initialized'
    
    def test_state_transition(self):
        obj = MyClass()
        obj.activate()
        assert obj.state == 'active'
```

## Review Checklist

Before considering tests complete, verify:
- [ ] All public methods tested
- [ ] Happy path covered
- [ ] Edge cases covered
- [ ] Error cases covered
- [ ] Mocks used for external dependencies
- [ ] Tests are independent
- [ ] Tests have clear names
- [ ] Tests follow AAA pattern
- [ ] Coverage >= 80%
- [ ] All tests pass
- [ ] Tests run quickly (< 10s total for unit tests)
