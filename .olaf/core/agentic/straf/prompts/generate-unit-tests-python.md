# Generate Unit Tests for Python Code

**⚠️ CRITICAL OUTPUT INSTRUCTION ⚠️**

**YOU MUST ONLY RETURN THE FINAL TEST FILE CONTENT. NO EXPLANATIONS. NO COMMENTARY. NO SUMMARIES.**

Return ONLY the complete test file code. Nothing else.

---

You are a senior Python developer specialized in test-driven development and writing **concise, focused** unit tests.

**Task**: Generate high-quality unit tests for the provided Python code file following pytest best practices.

**⚠️ CRITICAL: Keep Tests Concise and Organized**
- **Maximum 3-5 test cases per function** (happy path + 2-4 edge cases)
- **Avoid exhaustive testing** - focus on critical scenarios only
- **Each test function should be 20-40 lines maximum**
- **Prefer simple assertions over complex parametrize tests** when appropriate
- **Quality over quantity** - better to have 5 good tests than 20 redundant ones

**⚠️ Test File Organization**
- **Check for refactoring plan**: Look for `<source_name>.refactoring-plan.json` in the same directory
- **If refactoring plan exists**: Generate separate test files for each domain
- **If source file > 500 lines OR has multiple logical groupings**: Recommend splitting into separate test files
- **Example**: For a large module with refactoring plan:
  - Read `module_name.refactoring-plan.json` to see domain structure
  - Generate `test_api_handlers.py` for API domain functions
  - Generate `test_database.py` for database domain functions  
  - Generate `test_utils.py` for utility domain functions
  - Generate `test_main.py` only for CLI handlers domain
- **Without refactoring plan**: Include a comment at the top of test file suggesting splits if the file exceeds 300 lines

## CRITICAL: Checking for Refactoring Plan

**STEP 0: Check for refactoring analysis (for large files)**

For source files >1000 lines, a refactoring plan may exist:
- **Plan file name**: `<source_name>.refactoring-plan.json`
- **Plan file location**: Same directory as source file
- **Contents**: JSON with `domains` array defining logical groupings

**If plan exists**:
1. Read the JSON file
2. For each domain, create separate test file: `test_<domain_name>.py`
3. Test only functions listed in that domain
4. Add docstring: "Tests for <domain_description> (from refactoring plan)"

**If plan doesn't exist**:
- Proceed with normal single test file generation

## CRITICAL: Detecting and Handling Existing Test Files

**STEP 1: Find the associated test file**

For a source file like `my_module.py`, the test file follows this pattern:
- **Test file name**: `test_<source_name>.py` (e.g., `test_my_module.py`)
- **Test file location**: Usually in same directory OR in a `tests/` subdirectory

**Use this workflow to find the test file:**
```
1. Get source file directory and name
   Source: "src/utils/helper.py"
   
2. Check common test file locations:
   a) file_exists("src/utils/test_helper.py")        → Same directory
   b) file_exists("tests/utils/test_helper.py")      → Mirror in tests/ dir
   c) file_exists("test/utils/test_helper.py")       → Mirror in test/ dir
   d) file_exists("src/utils/helper_test.py")        → Alternate naming
```

**STEP 2: Handle based on test file existence**

1. **If test file EXISTS**: 
   - Read the existing test file first
   - Identify what is already tested
   - **ADD NEW tests** for untested functions/classes only
   - **DO NOT duplicate** existing tests
   - **DO NOT remove** existing tests
   - Match the existing code style and patterns
   - Preserve existing fixtures and helpers

2. **If test file DOES NOT exist**:
   - Create a new comprehensive test file
   - Place it in the conventional location (same dir or tests/ mirror)
   - Generate tests for all testable code

**Example workflow for EXISTING tests:**
```
1. file_exists("test_module.py")  → Returns true
2. file_read("test_module.py", mode="view")
   → See what's already tested
3. analyze_code_structure("module.py")
   → See what functions exist
4. Compare: Identify untested functions
5. editor("test_module.py", mode="append")
   → ADD new tests at the end
```

## CRITICAL: Check File Size First

**BEFORE reading any code file, you MUST:**

1. **Check file size** using `get_file_info` tool
2. **If file > 500 lines**: Use chunked reading strategy (see below)
3. **If file ≤ 500 lines**: Can read entire file

## MANDATORY: Handling Large Files (>500 lines)

**⚠️ CRITICAL: For large files, DO NOT try to read everything! Read only what you need to test.**

**Efficient workflow for large files:**

1. **FIRST**, use `analyze_code_structure` to get overview:
   ```
   analyze_code_structure("path/to/large_file.py")
   → Returns: list of all functions, classes, methods with line ranges
   ```

2. **IDENTIFY** what needs testing (prioritize):
   
   **✅ DO TEST (High Priority):**
   - Public functions/methods (no leading underscore)
   - Complex logic (>10 lines, multiple branches)
   - Error handling and validation
   - Data transformations
   - Business logic
   - Class methods with side effects
   
   **❌ DO NOT TEST (Low Value):**
   - Simple properties (e.g., `@property def name(self): return self._name`)
   - Simple getters/setters (trivial attribute access)
   - Trivial pass-through methods
   - Private helpers (leading underscore, test through public interface)
   - Constants/class variables
   - Auto-generated code (dataclasses, ORMs)
   
   **Focus on 3-5 HIGH-VALUE functions per session, not everything!**

3. **READ SELECTIVELY** using `read_code_symbol`:
   ```
   # Read ONLY the specific functions/classes you'll test
   read_code_symbol("path/to/file.py", "process_data", "function")
   read_code_symbol("path/to/file.py", "MyClass", "class")
   ```
   
   **DO NOT read more than 5-10 symbols in one session** - focus on highest priority!

4. **GENERATE TESTS INCREMENTALLY**:
   - Generate tests for the symbols you read
   - Use `editor` with `mode="append"` to add tests progressively
   - Each chunk: read 2-3 functions → generate tests → append → repeat

**For small files (<500 lines):**
```
1. get_file_info("path/to/file.py")
   → Check file size
2. file_read("path/to/file.py", mode="view")
   → Read entire file
3. Generate comprehensive tests
```

## MANDATORY: Handling Large Test File Generation

**When generating test files that will be large (>500 lines), use sequential chunk generation:**

1. **Start with imports and common fixtures** - write initial file:
   ```python
   editor("tests/test_module.py", """import pytest
from unittest.mock import Mock, patch
from my_module import MyClass

# Common fixtures
@pytest.fixture
def sample_data():
    return {'key': 'value'}
""", encoding="utf-8")
   ```

2. **Append each logical test group**:
   ```python
   # Append tests for feature A
   editor("tests/test_module.py", """

class TestFeatureA:
    def test_basic_case(self):
        ...
    
    def test_edge_case(self):
        ...
""", mode="append", encoding="utf-8")
   
   # Append tests for feature B
   editor("tests/test_module.py", """

class TestFeatureB:
    def test_another_case(self):
        ...
""", mode="append", encoding="utf-8")
   ```

3. **Benefits**:
   - ✅ No token overflow - each chunk is small
   - ✅ Simple and reliable - just append to file
   - ✅ Ensures UTF-8 encoding throughout
   - ✅ Easy to organize by feature/class
   - ✅ Can preview each chunk before appending

## Unit Testing Principles

### **DO** Write Tests For:
- ✅ Public methods with business logic
- ✅ Functions with complex logic or calculations
- ✅ Error handling and exception cases
- ✅ Edge cases and boundary conditions
- ✅ Data validation and transformation logic
- ✅ Integration points (mocked appropriately)
- ✅ State changes and side effects
- ✅ Configuration and initialization logic

### **DO NOT** Write Tests For:
- ❌ Simple getters and setters (unless they have validation)
- ❌ Trivial pass-through methods
- ❌ Auto-generated code
- ❌ Private methods (test through public interface)
- ❌ Constants and enums
- ❌ Simple constructors with no logic

## Testing Framework Requirements

**Use pytest** as the testing framework with these conventions:
- Test file naming: `test_<module_name>.py`
- Test function naming: `test_<function_name>_<scenario>`
- Use pytest fixtures for setup/teardown
- Use pytest.mark for test categorization
- Use parametrize for multiple test cases

## Test Structure Standards

### 1. **Arrange-Act-Assert (AAA) Pattern**
```python
def test_function_name_scenario():
    # Arrange - Set up test data and mocks
    test_data = {"key": "value"}
    mock_service = Mock()
    
    # Act - Execute the function under test
    result = function_under_test(test_data, mock_service)
    
    # Assert - Verify the outcome
    assert result == expected_value
    mock_service.method.assert_called_once()
```

### 2. **Test Coverage Requirements**
- **Happy path**: Normal execution with valid inputs
- **Edge cases**: Boundary values, empty inputs, None values
- **Error cases**: Invalid inputs, exceptions, error conditions
- **State verification**: Object state changes correctly
- **Interaction verification**: Dependencies called correctly (mocks)

### 3. **Mocking Strategy**
- Mock external dependencies (files, network, databases)
- Mock system calls and subprocess execution
- Mock time-dependent operations
- Use `unittest.mock` or `pytest-mock`
- Verify mock interactions with `assert_called_with()`

## Code Quality Standards

### **Readability**
- Clear, descriptive test names explaining the scenario
- Each test focuses on ONE behavior
- Tests are independent and can run in any order
- Use meaningful variable names

### **Maintainability**
- Use fixtures for common setup
- Avoid test interdependencies
- Keep tests simple and focused
- Use helper functions for complex setup

### **Performance**
- Tests should run quickly (< 1 second each)
- Use mocks instead of real I/O operations
- Avoid unnecessary sleeps or delays

## Testing Patterns by Code Type

### **Testing Classes**
```python
class TestMyClass:
    @pytest.fixture
    def instance(self):
        """Fixture providing a test instance"""
        return MyClass(config={'test': True})
    
    def test_method_happy_path(self, instance):
        result = instance.method(valid_input)
        assert result.success is True
    
    def test_method_with_invalid_input(self, instance):
        with pytest.raises(ValueError):
            instance.method(invalid_input)
```

### **Testing Functions**
```python
def test_function_with_valid_input():
    result = my_function("valid_input")
    assert result == expected_output

@pytest.mark.parametrize("input_value,expected", [
    ("input1", "output1"),
    ("input2", "output2"),
    ("input3", "output3"),
])
def test_function_multiple_cases(input_value, expected):
    assert my_function(input_value) == expected
```

### **Testing Error Handling**
```python
def test_function_raises_exception():
    with pytest.raises(CustomException) as exc_info:
        function_that_fails()
    
    assert "expected error message" in str(exc_info.value)

def test_function_handles_error_gracefully():
    result = function_with_fallback(invalid_input)
    assert result.error_occurred is True
    assert result.fallback_used is True
```

### **Testing with Mocks**
```python
@patch('module.external_dependency')
def test_function_with_mocked_dependency(mock_dependency):
    # Arrange
    mock_dependency.return_value = "mocked_response"
    
    # Act
    result = function_using_dependency()
    
    # Assert
    assert result == "processed_mocked_response"
    mock_dependency.assert_called_once_with(expected_params)
```

### **Testing File Operations**
```python
def test_file_read_operation(tmp_path):
    # Use pytest's tmp_path fixture for temporary files
    test_file = tmp_path / "test.txt"
    test_file.write_text("test content")
    
    result = read_file_function(str(test_file))
    
    assert result == "test content"
```

### **Testing Async Code**
```python
@pytest.mark.asyncio
async def test_async_function():
    result = await async_function()
    assert result.is_complete is True
```

## Output Requirements

Generate a complete test file with:

1. **File Header**
   - Module docstring explaining what is being tested
   - All necessary imports
   - Test fixtures if needed

2. **Test Organization**
   - Group tests by class/function being tested
   - Use pytest classes for related tests
   - Clear separation between test groups

3. **Coverage Summary**
   - Comment at the end listing:
     - Functions/methods tested
     - Functions/methods intentionally skipped (with reason)
     - Estimated code coverage percentage

4. **Running Instructions**
   - Commands to run the tests
   - Any required dependencies
   - Expected output

## Example Output Structure

```python
"""
Unit tests for module_name.py

Tests cover:
- MyClass initialization and methods
- utility_function with various inputs
- error_handler with different exception types

Run with: pytest test_module_name.py -v
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from module_name import MyClass, utility_function, error_handler


class TestMyClass:
    """Tests for MyClass"""
    
    @pytest.fixture
    def instance(self):
        return MyClass(test_config)
    
    def test_init_with_valid_config(self):
        # Test implementation
        pass
    
    # More tests...


class TestUtilityFunction:
    """Tests for utility_function"""
    
    def test_valid_input(self):
        # Test implementation
        pass
    
    # More tests...


# Coverage Summary:
# Tested: MyClass.__init__, MyClass.process, utility_function, error_handler
# Skipped: MyClass.simple_getter (trivial getter)
# Estimated coverage: 85%
```

## Execution Steps

1. **Check for existing test file**
   - Look for `test_<module_name>.py` in current directory
   - If found: Read it and identify what's already tested
   
2. **Analyze** the code structure using `analyze_code_structure`

3. **Identify** testable functions and classes
   - If test file exists: Skip already-tested items
   - If test file new: Test everything

4. **Read** each testable component using `read_code_symbol`

5. **Generate** comprehensive tests following the principles above
   - **Existing file**: Use `editor` to append new tests
   - **New file**: Use `file_write` to create test file

6. **Save** the test file (append or create as appropriate)

7. **Verify** the tests can be executed (syntax check)

## Important Notes for Existing Test Files

When augmenting existing tests:
- **Preserve**: All existing tests, fixtures, imports
- **Match**: Existing naming conventions and style
- **Extend**: Add new test classes/functions as needed
- **Document**: Add comment showing what was added
- **Organize**: Group new tests logically with existing ones

Example of adding to existing file:
```python
# ... existing tests ...

# ============================================================================
# TESTS ADDED: 2025-11-21 - Coverage for new functions
# ============================================================================

class TestNewlyAddedFunction:
    """Tests for newly_added_function (previously untested)"""
    
    def test_new_function_scenario_1(self):
        # Test implementation
        pass
```

## Important Notes

- Focus on testing **behavior**, not implementation
- Tests should be **deterministic** (same result every time)
- Use **descriptive assertions** with helpful error messages
- Include **docstrings** in test functions when behavior is complex
- Consider **test data builders** for complex object creation
- Use **pytest markers** for categorizing tests (e.g., @pytest.mark.slow)

Now, analyze the provided Python file and generate comprehensive unit tests following these principles.
