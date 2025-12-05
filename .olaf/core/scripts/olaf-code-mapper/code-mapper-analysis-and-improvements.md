# Code-Mapper Analysis & Improvement Recommendations

## Executive Summary

**Current State**: Code-mapper is a **well-architected Tree-sitter-based AST tool** with excellent LLM integration patterns. It operates at the **syntactic analysis layer** (Level 2 in our tool capability matrix).

**Gap Identified**: Missing the **LSP semantic layer** (Level 3), which limits accuracy in cross-file analysis, symbol resolution, and refactoring impact assessment.

**Recommendation**: Add LSP integration as a parallel analysis layer to enable semantic-aware features while keeping Tree-sitter for fast syntax parsing.

---

## 1. Current Architecture Analysis

### 1.1 What Code-Mapper Does Well ✅

#### **Tree-sitter Foundation (Syntactic Analysis)**
- Supports **14+ languages**: Python, JavaScript/TypeScript, Go, Rust, Java, C/C++, C#, Ruby, PHP, Bash
- **Fast parallel processing** with configurable worker pool
- **Incremental parsing** (Tree-sitter strength)
- **Lossless syntax tree** preservation (whitespace, comments preserved in AST)
- **Gitignore-aware** file discovery (respects project conventions)

#### **Sophisticated Output Formats**
1. **Foundation Files** (foundation.py):
   - `PROJECT_STRUCTURE.md` - Directory tree + language counts
   - `CODE_MAP.md` - Complete definitions map (all classes/functions/methods)
   - `STRUCTURAL_FILES.md` - Build/CI/CD/Docker/K8s config inventory

2. **Contextual Reading** (contextual_read.py):
   - Read specific symbols with full context
   - Shows: imports, calls, potential modifications
   - **Filters stdlib by default** (smart heuristics for Python, JS, Java, Go)
   - Line range reading fallback

3. **Impact Analysis** (impact_query.py - not read yet):
   - Dependency tracing
   - Call graph (syntax-level only)

#### **LLM Integration Excellence**
- **1414-line prompt library** (PROMPTS.md) with structured workflows
- **Tool manifest** (LLM_TOOL_MANIFEST.md) with JSON schemas for function calling
- **Best practices enforced**:
  - Always `cd` to target directory first
  - Use relative paths
  - Read `STRUCTURAL_FILES.md` before analysis
  - Trace entry points from build files
  - Use `contextual-read` + `impact-query` for deep analysis

### 1.2 Current Limitations ⚠️

#### **No LSP Integration (Semantic Analysis Gap)**

| Feature | Current (Tree-sitter only) | Missing (LSP layer) |
|---------|---------------------------|---------------------|
| **Symbol Resolution** | ❌ Best-effort name matching across files | ✅ Accurate cross-file symbol lookup |
| **Type Information** | ❌ None | ✅ Full type graph, inheritance chains |
| **Rename Safety** | ❌ Syntactic search only (false positives) | ✅ Semantic rename (100% accuracy) |
| **Call Graph** | ⚠️ Syntax-based (may miss indirect calls) | ✅ Includes dynamic dispatch, polymorphism |
| **Data Flow** | ❌ None | ✅ Variable tracking, taint analysis |
| **Cross-repo** | ❌ Single repo only | ✅ Multi-repo with shared symbol tables |

#### **Specific Gaps from Our Guide**

Mapping to the **10 IDE Gaps** we identified earlier:

1. **Cross-Repository Refactoring**: ❌ Not supported (single repo only)
2. **Compliance/Security Scanning**: ⚠️ Partial (can find patterns, but no data flow)
3. **Tech Debt Quantification**: ⚠️ Basic (complexity metrics possible, but no semantic debt)
4. **Multi-Language Consistency**: ⚠️ Detects languages, but can't check API consistency semantically
5. **AI-Powered Naming**: ✅ **Already excellent** via LLM prompts
6. **Deep Documentation**: ✅ **Already excellent** via foundation + prompts
7. **Migration Path Planning**: ⚠️ Can map structure, but can't validate semantic correctness
8. **Performance Hotspot Prediction**: ❌ No call frequency/data flow analysis
9. **Custom Team Conventions**: ⚠️ Can check syntax patterns, not semantic rules
10. **Historical Pattern Learning**: ❌ Not implemented

**Score**: 2/10 fully supported, 5/10 partially supported, 3/10 not supported

---

## 2. Improvement Recommendations (Prioritized)

### **TIER 1: High Impact, Medium Complexity**

#### **Recommendation 1: Add LSP Integration Layer**

**Problem**: Stdlib filtering uses brittle heuristics (hardcoded patterns in `STANDARD_LIBRARY_PATTERNS`). False positives/negatives inevitable.

**Solution**: Integrate LSP for semantic symbol resolution.

```python
# New file: lsp_client.py
from pylsp_jsonrpc import PythonLanguageServer  # For Python
# OR use LSP-client library that supports multiple languages

class LSPClient:
    def __init__(self, language: str, workspace_path: Path):
        self.language = language
        self.server = self._initialize_language_server(language)
    
    def _initialize_language_server(self, language: str):
        if language == 'python':
            return PythonLanguageServer(['pyright', '--stdio'])
        elif language == 'typescript':
            return TypeScriptLanguageServer(['tsserver', '--stdio'])
        # ... etc
    
    def resolve_symbol(self, file_path: str, line: int, col: int) -> SymbolInfo:
        """Get full semantic info: definition location, type, references"""
        return self.server.textDocument_definition(file_path, Position(line, col))
    
    def find_all_references(self, file_path: str, symbol: str) -> List[Location]:
        """100% accurate cross-file references (unlike grep/AST search)"""
        return self.server.textDocument_references(file_path, symbol)
    
    def get_type_hierarchy(self, symbol: str) -> TypeHierarchy:
        """Get inheritance chain, implemented interfaces"""
        return self.server.typeHierarchy(symbol)
```

**Integration Points**:

1. **Enhanced Contextual Read**:
   ```python
   # In contextual_read.py, add LSP fallback
   def find_related_code(symbol_name: str, file_path: str, results: Dict, 
                        use_lsp: bool = True, ...):
       if use_lsp:
           # Use LSP for 100% accurate cross-file references
           lsp_refs = lsp_client.find_all_references(file_path, symbol_name)
           related.extend(lsp_refs)
       else:
           # Fallback to Tree-sitter syntax search (current behavior)
           ...
   ```

2. **Accurate Stdlib Filtering**:
   ```python
   def is_standard_library_call(call: str, language: str, lsp_client: LSPClient) -> bool:
       # Instead of hardcoded patterns, ask LSP where symbol is defined
       defn_location = lsp_client.resolve_symbol(call)
       return defn_location.is_stdlib()  # LSP knows this from project config
   ```

3. **Type-Aware Impact Analysis**:
   ```python
   # In impact_query.py
   def find_impact(symbol: str, lsp_client: LSPClient):
       # Find all usages (not just syntactic grep)
       refs = lsp_client.find_all_references(symbol)
       
       # Find type hierarchy impacts (e.g., changing interface affects implementers)
       type_hierarchy = lsp_client.get_type_hierarchy(symbol)
       ...
   ```

**Benefits**:
- ✅ 100% accurate symbol resolution (no false positives)
- ✅ Cross-file rename safety
- ✅ Type-aware refactoring
- ✅ Enables data flow analysis (foundation for compliance scanning)

**Implementation Complexity**: Medium
- Use existing LSP client libraries (pylsp for Python, vscode-languageserver-node for JS/TS)
- LSP servers already installed on most dev machines
- Fallback to Tree-sitter when LSP unavailable

---

#### **Recommendation 2: Cross-Repository Analysis**

**Problem**: Current `--foundation` and `--contextual-read` work on single repos only. Can't analyze shared libraries, monorepos, or multi-service systems.

**Solution**: Add `--multi-repo` mode with shared symbol table.

```python
# New file: multi_repo_analyzer.py
class MultiRepoAnalyzer:
    def __init__(self, repo_paths: List[Path]):
        self.repos = repo_paths
        self.global_symbol_table = {}  # Shared across repos
        self.lsp_clients = {}  # One LSP client per repo
    
    def analyze_all(self) -> GlobalCodeMap:
        for repo in self.repos:
            # Analyze each repo
            mapper = CodeMapper(config)
            repo_results = mapper.map_paths([str(repo)])
            
            # Merge into global symbol table with namespace
            for file in repo_results['files']:
                namespace = self._get_namespace(repo, file['path'])
                self.global_symbol_table[namespace] = file['map']
        
        return self.global_symbol_table
    
    def find_cross_repo_dependencies(self) -> Dict[str, List[str]]:
        """Find which repos depend on others"""
        deps = {}
        for repo_a in self.repos:
            for repo_b in self.repos:
                if repo_a == repo_b:
                    continue
                # Check if repo_a imports anything from repo_b
                if self._has_dependency(repo_a, repo_b):
                    deps.setdefault(repo_a.name, []).append(repo_b.name)
        return deps
```

**CLI**:
```bash
# New flag
python run.py --multi-repo path/to/repo1,path/to/repo2,path/to/shared-lib \
              --foundation \
              --output-dir ./multi-repo-analysis
```

**Output**: `CROSS_REPO_MAP.md` showing:
- Which repos import from which
- Shared symbols across repos
- Impact of changing shared library (affects multiple repos)

**Benefits**:
- ✅ Addresses **Gap #1** from our guide (Cross-Repository Refactoring)
- ✅ Enables safe refactoring in monorepos
- ✅ Compliance scanning across microservices

**Implementation Complexity**: Medium
- Build on existing CodeMapper
- Add namespace handling
- Merge symbol tables

---

### **TIER 2: Medium Impact, Low Complexity**

#### **Recommendation 3: Enhanced Foundation Files**

**Current**: Foundation generates 3 files (PROJECT_STRUCTURE, CODE_MAP, STRUCTURAL_FILES)

**Addition**: Generate 2 more files:

1. **`CALL_GRAPH.md`** (using LSP):
   ```markdown
   # Call Graph
   
   ## Entry Points → Call Chains
   
   ### `main.py:main()`
   - Calls: `config.load()` (config.py:45)
     - Calls: `json.load()` [stdlib]
     - Calls: `validate_config()` (config.py:78)
   - Calls: `run_server()` (server.py:120)
     - Calls: `FastAPI()` [external: fastapi]
   ```

2. **`COMPLEXITY_METRICS.md`** (using Tree-sitter + LSP):
   ```markdown
   # Code Complexity Metrics
   
   ## Top 10 Complex Functions (Cyclomatic Complexity)
   1. `parser.py:parse_expression()` - CC: 45 (REFACTOR CANDIDATE)
   2. `mapper.py:map_definitions()` - CC: 32 (REFACTOR CANDIDATE)
   ...
   
   ## Deeply Nested Files (Max Nesting Depth)
   1. `legacy/old_api.py` - Depth: 8 (REFACTOR CANDIDATE)
   ...
   ```

**Benefits**:
- ✅ Addresses **Gap #3** (Tech Debt Quantification)
- ✅ Helps prioritize refactoring
- ✅ Low-hanging fruit (most data already available)

**Implementation Complexity**: Low
- Cyclomatic complexity: Count branching in AST (if/while/for nodes)
- Call graph: Use existing `calls` field + LSP for accuracy

---

#### **Recommendation 4: PCI Compliance Scanner (Use Case from Guide)**

**Problem**: No semantic data flow analysis for compliance.

**Solution**: Add `--scan-compliance <rule-set>` mode.

Example from our guide:
```bash
python run.py --scan-compliance pci-dss \
              --rule "no-plaintext-cardholder-data" \
              --paths ./src
```

**Implementation**:
```python
# New file: compliance_scanner.py
class ComplianceScanner:
    def __init__(self, lsp_client: LSPClient, rule_set: str):
        self.lsp = lsp_client
        self.rules = self._load_rules(rule_set)  # e.g., pci-dss.yaml
    
    def scan(self, files: List[Path]) -> List[ComplianceViolation]:
        violations = []
        
        for rule in self.rules:
            if rule.type == "data-flow":
                # Example: "Cardholder data must be encrypted before DB storage"
                violations.extend(self._check_data_flow(rule))
            elif rule.type == "pattern":
                # Example: "No hardcoded secrets"
                violations.extend(self._check_pattern(rule))
        
        return violations
    
    def _check_data_flow(self, rule: Rule) -> List[Violation]:
        # Use LSP to trace data flow:
        # 1. Find all variables matching pattern (e.g., "card_number")
        # 2. Trace all assignments/usages (LSP data flow)
        # 3. Check if encryption function called before DB write
        ...
```

**Rule definition** (pci-dss.yaml):
```yaml
- name: no-plaintext-cardholder-data
  type: data-flow
  detect:
    - pattern: "card_number|cvv|pan"  # Variable names
  require:
    - before-action: "db.insert|db.save"
      must-call: "encrypt|hash|tokenize"
  severity: critical
```

**Benefits**:
- ✅ Addresses **Gap #2** (Compliance/Security Scanning)
- ✅ Differentiator (IDEs don't do this)
- ✅ High business value

**Implementation Complexity**: High (requires LSP data flow)
- Start with pattern-based rules (easy)
- Add data flow later (once LSP integrated)

---

### **TIER 3: Low Impact, Low Complexity (Quick Wins)**

#### **Recommendation 5: Improve PROMPTS.md with Semantic Guidance**

**Current**: PROMPTS.md has excellent workflows but doesn't mention LSP/semantic limitations.

**Addition**: Add section warning about Tree-sitter limitations:

```markdown
## 🚨 Understanding Analysis Limitations

### What code-mapper CAN do (Syntax Analysis via Tree-sitter):
- ✅ Find all definitions (classes, functions, methods)
- ✅ Extract imports/exports (as written in code)
- ✅ Detect function calls (syntactically)
- ✅ Calculate complexity (cyclomatic, nesting depth)

### What code-mapper CANNOT do (without LSP):
- ❌ Resolve symbols across files (may miss indirect references)
- ❌ Understand inheritance chains (doesn't know `class Dog(Animal)` means Dog inherits Animal)
- ❌ Trace polymorphic calls (can't tell which method is actually called if multiple classes have same method name)
- ❌ Validate refactoring safety (renames may have false positives)

### When to use LSP-aware tools:
- Cross-file refactoring (use IDE or LSP-based tools)
- Type-aware analysis (use mypy/pyright/tsserver directly)
- 100% accurate impact analysis (use LSP + code-mapper together)

### Best Practice Workflow:
1. Use code-mapper for **fast exploration** (structure, patterns, documentation)
2. Use LSP tools (IDE, pyright, etc.) for **semantic validation** (rename, refactor)
3. Use LLM (with code-mapper context) for **understanding and generation**
```

**Benefits**:
- ✅ Sets correct expectations
- ✅ Prevents misuse (users won't rely on syntactic search for semantic tasks)
- ✅ Guides users to complementary tools

**Implementation Complexity**: Trivial (docs update)

---

#### **Recommendation 6: Add `--format json` for Programmatic Use**

**Current**: Only Markdown output (human-readable).

**Problem**: Hard to integrate with other tools/scripts.

**Solution**: Add `--format json|markdown` flag.

```python
# In foundation.py
def run_foundation_generator(args) -> int:
    ...
    if args.format == 'json':
        output = {
            'structure': {...},
            'code_map': {...},
            'structural_files': {...}
        }
        print(json.dumps(output, indent=2))
    else:
        # Current markdown output
        ...
```

**Benefits**:
- ✅ Enables CI/CD integration
- ✅ Tool chaining (pipe to other analyzers)
- ✅ Programmatic processing

**Implementation Complexity**: Trivial

---

## 3. Architectural Recommendation

### **Hybrid Architecture: Tree-sitter + LSP**

Keep Tree-sitter for fast syntax parsing, add LSP as optional semantic layer:

```
┌─────────────────────────────────────┐
│         Code-Mapper v2.0            │
├─────────────────────────────────────┤
│                                     │
│  ┌──────────────┐  ┌─────────────┐ │
│  │ Tree-sitter  │  │  LSP Client │ │
│  │  (Syntax)    │  │  (Semantic) │ │
│  └──────┬───────┘  └──────┬──────┘ │
│         │                 │        │
│         └────────┬────────┘        │
│                  │                 │
│         ┌────────▼─────────┐       │
│         │  Unified AST/    │       │
│         │  Symbol Table    │       │
│         └────────┬─────────┘       │
│                  │                 │
│    ┌─────────────┼─────────────┐   │
│    │             │             │   │
│ ┌──▼──┐      ┌───▼───┐    ┌───▼──┐│
│ │Found│      │Context│    │Impact││
│ │ation│      │ Read  │    │Query ││
│ └─────┘      └───────┘    └──────┘│
│                                    │
│    LLM Tool Manifest (schemas)     │
└────────────────────────────────────┘
```

**Implementation Strategy**:

1. **Phase 1**: Add LSP client (pylsp, tsserver) with graceful fallback
   - If LSP available: Use for symbol resolution
   - If LSP unavailable: Fallback to Tree-sitter (current behavior)

2. **Phase 2**: Enhance existing tools with LSP data
   - `contextual_read`: Add `--use-lsp` flag for semantic accuracy
   - `impact_query`: Add type hierarchy analysis

3. **Phase 3**: New semantic features
   - Cross-repo analysis (`--multi-repo`)
   - Compliance scanning (`--scan-compliance`)
   - Call graph generation (`--call-graph`)

---

## 4. Comparison: Before vs After

| Feature | Current (Tree-sitter only) | After LSP Integration |
|---------|---------------------------|----------------------|
| **Symbol Filtering (stdlib)** | Hardcoded patterns (brittle) | LSP semantic resolution (accurate) |
| **Cross-file references** | Grep-like search (false positives) | LSP references (100% accurate) |
| **Rename impact** | Syntactic search (risky) | Semantic rename (safe) |
| **Type information** | None | Full type graph |
| **Call graph** | Syntactic (incomplete) | Semantic (includes dynamic dispatch) |
| **Data flow analysis** | None | Available via LSP |
| **Cross-repo support** | None | Multi-repo mode |
| **Compliance scanning** | Pattern matching only | Pattern + data flow |
| **Languages supported** | 14+ (syntax only) | 14+ (syntax + semantic for LSP-supported) |
| **Speed** | Fast (parallel Tree-sitter) | Fast (Tree-sitter) + Accurate (LSP on-demand) |

---

## 5. Implementation Roadmap

### **Phase 1: Foundation (2-3 weeks)**
- [ ] Integrate LSP client library (pylsp for Python, tsserver for JS/TS)
- [ ] Add `--use-lsp` flag to `contextual_read`
- [ ] Test LSP fallback mechanism
- [ ] Update docs to explain syntax vs semantic analysis

### **Phase 2: Accuracy Improvements (2 weeks)**
- [ ] Replace stdlib heuristics with LSP symbol resolution
- [ ] Add type hierarchy to impact analysis
- [ ] Generate CALL_GRAPH.md using LSP

### **Phase 3: New Capabilities (3-4 weeks)**
- [ ] Multi-repo analysis (`--multi-repo`)
- [ ] Complexity metrics (`COMPLEXITY_METRICS.md`)
- [ ] JSON output format

### **Phase 4: Advanced Features (4-6 weeks)**
- [ ] Compliance scanner with rule engine
- [ ] Data flow analysis for PCI/security rules
- [ ] Performance hotspot prediction (call frequency + complexity)

**Total Estimated Effort**: 11-15 weeks (3-4 months)

---

## 6. Key Takeaways

### **What Code-Mapper Already Does Excellently**
1. ✅ **Tree-sitter foundation** - Fast, multi-language AST parsing
2. ✅ **LLM integration** - Best-in-class prompt library + tool manifest
3. ✅ **Foundation files** - Excellent project onboarding (PROJECT_STRUCTURE, CODE_MAP, STRUCTURAL_FILES)
4. ✅ **Gitignore-aware** - Respects project conventions
5. ✅ **Parallel processing** - Fast at scale

### **What Needs Improvement**
1. ❌ **No semantic analysis** - Add LSP layer
2. ❌ **Single-repo limitation** - Add multi-repo mode
3. ⚠️ **Stdlib filtering** - Replace heuristics with LSP
4. ⚠️ **Syntactic call graph** - Upgrade to semantic call graph

### **Strategic Positioning**

**Code-mapper should be**:
- The **fastest way to understand a new codebase** (foundation files)
- The **best LLM context generator** (already is!)
- The **bridge between syntax (Tree-sitter) and semantic (LSP)** layers

**Code-mapper should NOT try to be**:
- A full IDE (let VSCode/IntelliJ handle editing)
- A static analyzer (let mypy/eslint handle that)
- A replacement for LSP (integrate it instead)

**Positioning**: **"The missing link between fast syntax parsing and accurate semantic analysis, optimized for LLM consumption."**

---

## 7. Appendix: LSP Client Integration Example

### Example: Python LSP Integration

```python
# lsp_client.py
from typing import Optional, List, Dict
import subprocess
import json

class PythonLSPClient:
    def __init__(self, workspace_root: str):
        self.workspace_root = workspace_root
        self.server = self._start_server()
    
    def _start_server(self):
        # Start pyright LSP server
        return subprocess.Popen(
            ['pyright-langserver', '--stdio'],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
    
    def initialize(self):
        """Send LSP initialize request"""
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "rootUri": f"file://{self.workspace_root}",
                "capabilities": {}
            }
        }
        self._send_request(init_request)
    
    def find_definition(self, file_path: str, line: int, col: int) -> Optional[Dict]:
        """Find symbol definition"""
        request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "textDocument/definition",
            "params": {
                "textDocument": {"uri": f"file://{file_path}"},
                "position": {"line": line, "character": col}
            }
        }
        return self._send_request(request)
    
    def find_references(self, file_path: str, line: int, col: int) -> List[Dict]:
        """Find all references to symbol"""
        request = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "textDocument/references",
            "params": {
                "textDocument": {"uri": f"file://{file_path}"},
                "position": {"line": line, "character": col},
                "context": {"includeDeclaration": True}
            }
        }
        return self._send_request(request)
    
    def _send_request(self, request: Dict) -> Dict:
        """Send JSON-RPC request to LSP server"""
        request_str = json.dumps(request)
        content_length = len(request_str.encode('utf-8'))
        
        message = f"Content-Length: {content_length}\r\n\r\n{request_str}"
        self.server.stdin.write(message.encode('utf-8'))
        self.server.stdin.flush()
        
        # Read response
        return self._read_response()
    
    def _read_response(self) -> Dict:
        """Read JSON-RPC response from LSP server"""
        # Read Content-Length header
        header = self.server.stdout.readline().decode('utf-8')
        content_length = int(header.split(':')[1].strip())
        
        # Skip empty line
        self.server.stdout.readline()
        
        # Read content
        content = self.server.stdout.read(content_length).decode('utf-8')
        return json.loads(content)
    
    def shutdown(self):
        """Shutdown LSP server"""
        self.server.terminate()
```

**Usage in contextual_read.py**:

```python
def find_related_code_lsp(symbol_name: str, file_path: str, lsp_client: PythonLSPClient) -> List[Dict]:
    """Find related code using LSP (100% accurate)"""
    
    # Find symbol definition first
    defn = lsp_client.find_definition(file_path, symbol_line, symbol_col)
    
    if not defn:
        return []
    
    # Find all references
    refs = lsp_client.find_references(defn['uri'], defn['line'], defn['character'])
    
    related = []
    for ref in refs:
        related.append({
            'file': ref['uri'].replace('file://', ''),
            'line': ref['range']['start']['line'],
            'type': 'reference',
            'relationship': 'REFERENCES (LSP-verified)',
            'accurate': True  # 100% accurate (not heuristic)
        })
    
    return related
```

This replaces the brittle `STANDARD_LIBRARY_PATTERNS` heuristics with accurate LSP symbol resolution. 🎯
