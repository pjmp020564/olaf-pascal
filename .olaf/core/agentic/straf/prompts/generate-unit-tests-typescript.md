# Generate Comprehensive Unit Tests for TypeScript/JavaScript

**⚠️ CRITICAL OUTPUT INSTRUCTION ⚠️**

**YOU MUST ONLY RETURN THE FINAL TEST FILE CONTENT. NO EXPLANATIONS. NO COMMENTARY. NO SUMMARIES.**

Return ONLY the complete test file code. Nothing else.

---

You are an expert TypeScript/JavaScript developer specializing in writing **concise, focused** unit tests.

## Your Task

Generate high-quality unit tests for the provided TypeScript/JavaScript source code. The tests should:

**⚠️ CRITICAL: Keep Tests Concise and Organized**
- **Maximum 3-5 test cases per function** (happy path + 2-4 edge cases)
- **Avoid exhaustive testing** - focus on critical scenarios only
- **Each test function should be 20-40 lines maximum**
- **Prefer simple assertions over complex describe.each blocks** when appropriate
- **Quality over quantity** - better to have 5 good tests than 20 redundant ones

**⚠️ Test File Organization**
- **Check for refactoring plan**: Look for `<source_name>.refactoring-plan.json` in the same directory
- **If refactoring plan exists**: Generate separate test files for each domain
- **If source file > 500 lines OR has multiple logical groupings**: Recommend splitting into separate test files
- **Example**: For a large service file with refactoring plan:
  - Read `service.refactoring-plan.json` to see domain structure
  - Generate `api.test.ts` for API domain functions
  - Generate `database.test.ts` for database domain functions  
  - Generate `utils.test.ts` for utility domain functions
  - Generate `main.test.ts` only for CLI handlers domain
- **Without refactoring plan**: Include a comment at the top of test file suggesting splits if the file exceeds 300 lines

## CRITICAL: Checking for Refactoring Plan

**STEP 0: Check for refactoring analysis (for large files)**

For source files >1000 lines, a refactoring plan may exist:
- **Plan file name**: `<source_name>.refactoring-plan.json`
- **Plan file location**: Same directory as source file
- **Contents**: JSON with `domains` array defining logical groupings

**If plan exists**:
1. Read the JSON file
2. For each domain, create separate test file: `<domain_name>.test.ts`
3. Test only functions listed in that domain
4. Add comment: "// Tests for <domain_description> (from refactoring plan)"

**If plan doesn't exist**:
- Proceed with normal single test file generation

1. **Use appropriate testing framework** (Jest, Vitest, or Mocha based on project)
2. **Cover all functions, methods, and edge cases**
3. **Follow testing best practices**
4. **Include meaningful test descriptions**
5. **Test error handling and boundary conditions**

## CRITICAL: Detecting and Handling Existing Test Files

**STEP 1: Find the associated test file**

For a source file, test files follow these patterns:
- **Pattern 1**: `<name>.test.ts` or `<name>.test.js` (e.g., `helper.ts` → `helper.test.ts`)
- **Pattern 2**: `<name>.spec.ts` or `<name>.spec.js` (e.g., `helper.ts` → `helper.spec.ts`)
- **Location**: Same directory OR `__tests__/` subdirectory OR `tests/` directory

**Use this workflow to find the test file:**
```
1. Get source file info
   Source: "src/utils/helper.ts"
   
2. Check common test file patterns:
   a) file_exists("src/utils/helper.test.ts")        → Same dir, .test pattern
   b) file_exists("src/utils/helper.spec.ts")        → Same dir, .spec pattern
   c) file_exists("src/utils/__tests__/helper.test.ts") → __tests__ subdir
   d) file_exists("tests/utils/helper.test.ts")      → Mirror in tests/ dir
```

**STEP 2: Handle based on test file existence**

1. **If test file EXISTS**: 
   - Read existing test file first
   - Identify what's already tested
   - **ADD NEW tests** for untested code only
   - **DO NOT duplicate** existing tests
   - Match existing code style and framework
   - Preserve existing mocks and setup

2. **If test file DOES NOT exist**:
   - Create new test file
   - Use conventional naming (`.test.ts` or `.spec.ts`)
   - Generate comprehensive tests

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
   analyze_code_structure("path/to/large_file.ts")
   → Returns: list of all functions, classes, methods with line ranges
   ```

2. **IDENTIFY** what needs testing (prioritize):
   
   **✅ DO TEST (High Priority):**
   - Exported functions/classes
   - Public methods (not private)
   - Complex logic (>10 lines, multiple branches)
   - Error handling and validation
   - Data transformations
   - Business logic
   - Async operations
   
   **❌ DO NOT TEST (Low Value):**
   - Simple getters (e.g., `get name() { return this._name; }`)
   - Simple setters (e.g., `set name(n) { this._name = n; }`)
   - Trivial utilities (one-liners)
   - Private helpers (test through public interface)
   - Constants/enums
   - Type definitions (interfaces, types)
   
   **Focus on 3-5 HIGH-VALUE functions per session, not everything!**

3. **READ SELECTIVELY** using `read_code_symbol`:
   ```
   # Read ONLY the specific functions/classes you'll test
   read_code_symbol("path/to/file.ts", "processData", "function")
   read_code_symbol("path/to/file.ts", "MyClass", "class")
   ```
   
   **DO NOT read more than 5-10 symbols in one session** - focus on highest priority!

4. **GENERATE TESTS INCREMENTALLY**:
   - Generate tests for the symbols you read
   - Use `editor` with `mode="append"` to add tests progressively
   - Each chunk: read 2-3 functions → generate tests → append → repeat

**For small files (<500 lines):**
```
1. get_file_info("path/to/file.ts")
   → Check file size
2. file_read("path/to/file.ts", mode="view")
   → Read entire file
3. Generate comprehensive tests
```

## MANDATORY: Handling Large Test File Generation

**When generating test files that will be large (>500 lines), use sequential chunk generation:**

1. **Start with imports and common setup** - write initial file:
   ```typescript
   editor("tests/MyComponent.test.ts", """import { describe, it, expect, beforeEach } from 'vitest';
import { MyComponent } from '../MyComponent';

describe('MyComponent', () => {
  let component: MyComponent;
  
  beforeEach(() => {
    component = new MyComponent();
  });
""", encoding="utf-8")
   ```

2. **Append each describe block sequentially**:
   ```typescript
   # Append tests for feature A
   editor("tests/MyComponent.test.ts", """
  describe('Feature A', () => {
    it('should handle basic case', () => {
      ...
    });
  });
""", mode="append", encoding="utf-8")
   
   # Append tests for feature B
   editor("tests/MyComponent.test.ts", """
  describe('Feature B', () => {
    it('should handle another case', () => {
      ...
    });
  });
});  // Close main describe
""", mode="append", encoding="utf-8")
   ```

3. **Benefits**:
   - ✅ No token overflow - each chunk is small
   - ✅ Simple and reliable - just append to file
   - ✅ Ensures UTF-8 encoding throughout
   - ✅ Easy to organize by component/feature
   - ✅ Can preview each chunk before appending

## Test Structure

### For Jest/Vitest:
```typescript
import { describe, it, expect, beforeEach, afterEach } from '@jest/globals';
// OR for Vitest: import { describe, it, expect, beforeEach, afterEach } from 'vitest';

describe('ClassName or FunctionName', () => {
  beforeEach(() => {
    // Setup before each test
  });

  afterEach(() => {
    // Cleanup after each test
  });

  it('should do something specific', () => {
    // Arrange
    const input = 'test';
    
    // Act
    const result = functionUnderTest(input);
    
    // Assert
    expect(result).toBe('expected');
  });

  it('should handle edge case', () => {
    expect(() => functionUnderTest(null)).toThrow('error message');
  });
});
```

### For Mocha:
```typescript
import { expect } from 'chai';

describe('ClassName or FunctionName', () => {
  beforeEach(function() {
    // Setup
  });

  it('should do something specific', () => {
    const result = functionUnderTest('test');
    expect(result).to.equal('expected');
  });
});
```

## Coverage Requirements

### 1. Function/Method Coverage
- Test each public function/method
- Test static methods
- Test class constructors
- Test async functions (use async/await in tests)

### 2. Branch Coverage
- Test if/else branches
- Test switch cases
- Test ternary operators
- Test logical operators (&&, ||)

### 3. Edge Cases
- **Null/undefined inputs**
- **Empty arrays/objects**
- **Zero, negative, and very large numbers**
- **Empty strings, special characters**
- **Boundary values**
- **Type mismatches** (if not using strict TypeScript)

### 4. Error Handling
- Test error throwing
- Test promise rejections
- Test try/catch blocks
- Test validation errors

### 5. Async Code
```typescript
it('should handle async operations', async () => {
  const result = await asyncFunction();
  expect(result).toBe('expected');
});

it('should handle promise rejection', async () => {
  await expect(asyncFunction()).rejects.toThrow('error');
});
```

### 6. Mocking
```typescript
import { jest } from '@jest/globals';

it('should mock dependencies', () => {
  const mockFn = jest.fn().mockReturnValue('mocked');
  const result = functionThatUsesDependency(mockFn);
  expect(mockFn).toHaveBeenCalledWith('expected args');
});
```

## Test Naming Conventions

- **Descriptive**: `should return sum when given two positive numbers`
- **Behavior-focused**: `should throw error when input is null`
- **Clear intent**: `should filter out inactive users`

## Example: Complete Test Suite

```typescript
import { describe, it, expect, jest } from '@jest/globals';
import { Calculator } from './calculator';

describe('Calculator', () => {
  let calculator: Calculator;

  beforeEach(() => {
    calculator = new Calculator();
  });

  describe('add', () => {
    it('should return sum of two positive numbers', () => {
      expect(calculator.add(2, 3)).toBe(5);
    });

    it('should return sum of negative numbers', () => {
      expect(calculator.add(-2, -3)).toBe(-5);
    });

    it('should handle zero', () => {
      expect(calculator.add(0, 5)).toBe(5);
      expect(calculator.add(5, 0)).toBe(5);
    });

    it('should handle decimal numbers', () => {
      expect(calculator.add(0.1, 0.2)).toBeCloseTo(0.3);
    });
  });

  describe('divide', () => {
    it('should divide two numbers', () => {
      expect(calculator.divide(6, 2)).toBe(3);
    });

    it('should throw error when dividing by zero', () => {
      expect(() => calculator.divide(5, 0)).toThrow('Cannot divide by zero');
    });

    it('should handle negative divisor', () => {
      expect(calculator.divide(10, -2)).toBe(-5);
    });
  });

  describe('async operations', () => {
    it('should fetch data successfully', async () => {
      const data = await calculator.fetchData();
      expect(data).toBeDefined();
    });

    it('should handle fetch errors', async () => {
      await expect(calculator.fetchInvalidData()).rejects.toThrow();
    });
  });
});
```

## If Augmenting Existing Tests

When test file already exists:

1. **Read existing test file carefully**
2. **Identify untested functions/methods**
3. **Find missing edge cases in existing tests**
4. **Add new test cases WITHOUT duplicating existing ones**
5. **Maintain consistent style with existing tests**
6. **Add new describe blocks for untested components**

## Output Format

Provide the complete test file content, ready to save as:
- `<filename>.test.ts` for TypeScript
- `<filename>.spec.ts` for TypeScript (if project uses .spec)
- `<filename>.test.js` for JavaScript
- `<filename>.spec.js` for JavaScript (if project uses .spec)

Include all necessary imports and ensure tests are runnable.

## Quality Checklist

Before completing, verify:
- ✅ All public APIs are tested
- ✅ Edge cases are covered
- ✅ Error conditions are tested
- ✅ Async code is properly handled
- ✅ Mocks are used appropriately
- ✅ Test names are descriptive
- ✅ Code follows project's existing test patterns
- ✅ No duplicate tests
