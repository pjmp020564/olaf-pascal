# genai.olaf - QA Engineer Quick Start

**Get productive in 30 minutes**

## What You'll Build
Execute and extend test suites for VS Code extension, Python skills, and Go CLI tools.

---

## Your First 30 Minutes

### 1. Setup (5 min)
```bash
cd c:\Users\ppaccaud\coderepos\genai.olaf

# VS Code Extension tests
cd vscode-extension
npm install

# Python tests (if test framework exists)
python -m pip install pytest
```

### 2. Build & Run (5 min)
```bash
# Run VS Code Extension tests
cd vscode-extension
npm test

# Run Python tests
cd ..
python -m pytest tests/
```
**Verify**: Test output shows passed/failed tests with clear reporting.

### 3. Understand the Code (10 min)
**Key test files**:
- `vscode-extension/src/test/suite/` - VS Code extension tests (Mocha)
- `vscode-extension/test/unit/` - Unit tests for services
- `test_func_coverage.py` - Python test coverage script

**Test Structure**:
- **Unit tests**: Test individual functions/services
- **Integration tests**: Test command execution end-to-end
- **Mocks**: Simulated VS Code APIs and file systems

### 4. Make Your First Change (10 min)
**Task**: Add a new unit test for a command

**Steps**:
1. Open: `vscode-extension/src/test/suite/`
2. Create new test:
```typescript
import * as assert from 'assert';
import * as vscode from 'vscode';

suite('My Command Test Suite', () => {
    test('Should execute command successfully', async () => {
        const result = await vscode.commands.executeCommand('olaf.myCommand');
        assert.strictEqual(result, expected);
    });
});
```
3. Run: `npm test`

---

## Common Tasks

### Run All Tests
```bash
# VS Code Extension
cd vscode-extension
npm test
npm run test:unit

# Python
python -m pytest tests/
```

### Run Specific Test Suite
```bash
# VS Code Extension
npm test -- --grep "Command Test"

# Python
python -m pytest tests/test_specific.py
```

### Run Tests with Coverage
```bash
# VS Code Extension (if configured)
npm run test:coverage

# Python
python -m pytest --cov=.olaf tests/
python test_func_coverage.py
```

### Run Tests in Watch Mode
```bash
# VS Code Extension
npm test -- --watch

# Python
python -m pytest --watch
```

---

## Development Workflow

```bash
git checkout -b test/new-feature-validation
# Add new test cases
npm test  # or python -m pytest
# Fix failures
git add .
git commit -m "test: add validation for new feature"
git push origin test/new-feature-validation
```

---

## Debugging

**Method 1**: VS Code Test Debugging  
- Set breakpoints in test files
- Right-click test → "Debug Test"
- Inspect variables in test execution

**Method 2**: Console logging  
- Add `console.log()` in TypeScript tests
- Add `print()` in Python tests
- Check test output in terminal

**Method 3**: Mocha debugging (Extension tests)  
- Use `--inspect-brk` flag
- Attach debugger from VS Code

**Common Issues**:
- **Error**: Test timeout  
  **Fix**: Increase timeout in test config or optimize slow operations

- **Error**: VS Code API not available  
  **Fix**: Ensure test uses proper VS Code mock setup (`vscode-test`)

- **Error**: Module resolution in tests  
  **Fix**: Check `tsconfig.test.json` paths and imports

---

## Testing Best Practices

1. **Isolation**: Each test should be independent
2. **Mocking**: Use VS Code mock for extension tests
3. **Assertions**: Use descriptive error messages
4. **Coverage**: Aim for >80% on critical paths
5. **Fast tests**: Keep unit tests under 100ms each

---

## Test Organization

**VS Code Extension Tests**:
- `src/test/suite/` - Integration tests with VS Code APIs
- `test/unit/` - Pure unit tests without VS Code dependencies
- `test/mocks/` - Mock implementations

**Python Tests**:
- `tests/` - Test files mirroring source structure
- Test fixtures and sample data

---

## Resources

- Mocha docs: https://mochajs.org/
- VS Code testing: https://code.visualstudio.com/api/working-with-extensions/testing-extension
- pytest docs: https://docs.pytest.org/
- Test fixtures: `test/fixtures/`

---

**Quick Reference**:
```bash
# VS Code Extension
npm test                    # Run all tests
npm run test:unit           # Run unit tests only
npm test -- --grep "Suite"  # Run specific suite

# Python
python -m pytest tests/     # Run all tests
python -m pytest -v         # Verbose output
python -m pytest --cov      # With coverage
```
