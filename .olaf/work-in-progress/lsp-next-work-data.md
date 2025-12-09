# LSP Next Work - Multi-Language Support Strategy

## Reusability Analysis: Java LSP Work for Other Languages

**Yes, the Java LSP work will be highly reusable, but with language-specific adaptations needed.**

---

## What Transfers Across Languages (Architecture)

### ✅ Fully Reusable Components

1. **LSP Client Architecture** (`lsp_client.py`)
   - Connection handling (stdio/socket)
   - JSON-RPC protocol implementation
   - Request/response management
   - Server lifecycle (initialize/shutdown)
   - **This is LSP-standard** → works for ALL languages

2. **Core LSP Operations** (same across languages)
   - `textDocument/definition` → find where symbol is defined
   - `textDocument/references` → find all usages
   - `textDocument/hover` → get type info
   - `textDocument/documentSymbol` → get file structure
   - `workspace/symbol` → search across project

3. **Integration Pattern**
   - Start server → Initialize → Query → Shutdown
   - Same workflow for Python, Go, C++, JavaScript, etc.

---

## What Needs Language-Specific Work

### ⚠️ Requires Adaptation Per Language

1. **Server Installation/Setup**
   ```python
   # Java
   jdtls → requires JDK, workspace setup, config
   
   # Python  
   pylance/pyright → npm install, python path
   
   # Go
   gopls → go install, module awareness
   
   # C/C++
   clangd → system install, compile_commands.json
   
   # JavaScript/TypeScript
   tsserver → npm install, tsconfig.json
   ```

2. **Initialization Parameters** (language-specific)
   ```python
   # Java needs:
   {'settings': {'java': {'home': jdk_path}}}
   
   # Python needs:
   {'settings': {'python': {'pythonPath': python_exe}}}
   
   # Go needs:
   {'settings': {'gopls': {'env': {'GOPATH': ...}}}}
   ```

3. **Project Structure Detection**
   - Java → `pom.xml`, `build.gradle`, `src/main/java/`
   - Python → `setup.py`, `pyproject.toml`, package structure
   - Go → `go.mod`, package directories
   - C++ → `CMakeLists.txt`, `compile_commands.json`

4. **Symbol Naming Conventions**
   - Java → `com.example.ClassName.methodName`
   - Python → `module.ClassName.method_name`
   - Go → `package.FunctionName`
   - C++ → `namespace::ClassName::methodName`

---

## Current Java Work

**What you've built:**

```
jal_int_lsp.py → Java-specific (jdtls integration)
lsp_client.py → UNIVERSAL (works for all)
find_callers_by_name.py → UNIVERSAL pattern
```

---

## Reusability Assessment

| Component | Java | Python | Go | C/C++ | JS/TS |
|-----------|------|--------|----|----|-------|
| `LSPClient` core | ✅ | ✅ | ✅ | ✅ | ✅ |
| Connection logic | ✅ | ✅ | ✅ | ✅ | ✅ |
| Protocol handling | ✅ | ✅ | ✅ | ✅ | ✅ |
| Find references | ✅ | ✅ | ✅ | ✅ | ✅ |
| Server config | ❌ | ❌ | ❌ | ❌ | ❌ |
| Project setup | ❌ | ❌ | ❌ | ❌ | ❌ |
| Symbol parsing | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ⚠️ |

**Legend:**
- ✅ = Fully reusable
- ❌ = Language-specific implementation needed
- ⚠️ = Partially reusable (requires adaptation)

---

## Strategy for Multi-Language Support

### Recommended Architecture

```python
# UNIVERSAL (already have)
lsp_client.py → Generic LSP client

# LANGUAGE-SPECIFIC (need one per language)
language_handlers/
  ├── java_handler.py → jdtls setup, Java symbols
  ├── python_handler.py → pylance setup, Python symbols  
  ├── go_handler.py → gopls setup, Go symbols
  └── cpp_handler.py → clangd setup, C++ symbols

# UNIFIED INTERFACE (create this)
lsp_manager.py → Auto-detects language, delegates to handler
```

### Usage Example

```python
# Auto-detect and use correct LSP
lsp = LSPManager.for_project("/path/to/any/project")
lsp.find_references("SomeSymbol")  # Works for any language
```

---

## Implementation Priority

Based on your TODO plan:

1. **Java (done)** ✅ - Proves the concept
2. **Go (next)** ← Extract patterns from Java, make generic LSP client
3. **Markdown** ← Simple LSP, good for testing abstraction
4. **C/C++** ← Different build system, tests flexibility
5. **Python, JS/TS, C#** ← Should be easy once pattern is proven

---

## Key Insight

**Do Go next** because it will **force you to abstract** the Java-specific parts. Once you have Java + Go working, the pattern for all other languages becomes clear.

---

## Benefits of LSP for Foundation

### Why Add LSP to Foundation?

| Feature | Tree-sitter Only | + LSP |
|---------|------------------|-------|
| Function definitions | ✓ | ✓ |
| Call graph | ✗ (guesses) | ✓ (accurate) |
| Type inference | ✗ | ✓ |
| Dependency resolution | ✗ | ✓ |
| Rename safety | ✗ | ✓ |
| Impact analysis | Limited | Comprehensive |
| Cross-file references | ✗ | ✓ |
| Inheritance tracking | ✗ | ✓ |

### Real-World Example

Your terminal command:
```bash
python find_callers_by_name.py IntActionHandler execute
```

- **With tree-sitter only**: Finds all methods named `execute`, many false positives
- **With LSP**: Finds only calls to `IntActionHandler.execute()` specifically

---

## Recommended Approach

**Use BOTH in foundation:**

1. **Tree-sitter** for fast syntax extraction (definitions, structure)
2. **LSP** for semantic layer (relationships, types, references)

This gives you the **best of both worlds**:
- Speed of tree-sitter for parsing
- Accuracy of LSP for understanding

This is exactly what you need for tasks like:
- Perl-to-Go translation (structure + semantics)
- Accurate impact analysis
- Safe refactoring
- Cross-language code migration
