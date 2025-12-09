# Idea: Perl-to-Go Translator

## Overview
Strategy for migrating complex Perl codebases to Go using LSP for structural analysis and LLM for semantic translation.

---

## Phase 1: Deep Analysis (LSP-Driven)

### 1. Dependency Mapping
- Use LSP to extract all `use`/`require` statements
- Build dependency graph (external CPAN modules + internal modules)
- Identify CPAN module → Go library equivalents
- Flag modules without Go equivalents for custom implementation

### 2. Symbol Extraction
- LSP: Get all package definitions, subroutines, variables
- Build complete symbol table with scopes
- Identify exported vs internal functions
- Map Perl packages → Go package structure

### 3. Call Graph Construction
- Use LSP `textDocument/references` for each function
- Build caller/callee relationships
- Identify entry points (main, exported APIs)
- Detect circular dependencies

### 4. Data Flow Analysis
- Track global variables, package variables
- Identify shared state (critical for Go concurrency)
- Map Perl's dynamic typing to Go's static types
- Find all `our`, `my`, `local` scopes

---

## Phase 2: Code Understanding (LLM-Driven)

### 5. Semantic Analysis
- Feed LSP-extracted code blocks to LLM
- Ask: "What does this Perl subroutine do?"
- Extract business logic separate from Perl idioms
- Document intent, not just syntax

### 6. Pattern Recognition
Identify Perl-specific patterns and their Go equivalents:
- `map`/`grep` → Go loops/filters
- Regex-heavy code → Go `regexp` or `strings`
- Hash manipulation → Go maps/structs
- References/dereferencing → Go pointers
- Object blessing → Go structs/interfaces

### 7. Type Inference
- Analyze usage patterns to infer types
- LLM: "This variable holds X, suggest Go type"
- Build type mapping table

---

## Phase 3: Incremental Rewrite

### 8. Bottom-Up Translation
- Start with leaf nodes (no dependencies)
- Translate utility functions first
- LSP validates no callers are missed
- Write Go equivalents with tests

### 9. Layer-by-Layer
- Move up dependency graph
- Translate each layer, test against Perl output
- Keep Perl running for comparison
- Use integration tests to validate behavior

### 10. Critical Path Focus
- Use call graph to identify hot paths
- Prioritize business-critical flows
- Defer rarely-used code

---

## Phase 4: Validation

### 11. Behavior Parity
- Run both Perl and Go side-by-side
- Compare outputs for same inputs
- Use LSP to ensure all code paths covered
- Identify discrepancies early

### 12. Performance Testing
- Benchmark Perl vs Go
- Validate Go improvements
- Profile both to understand differences

---

## Tooling Strategy

### Code-Mapper Integration

```bash
# 1. Extract Perl structure
lsp symbols <perl_file> | code-mapper analyze

# 2. Build call graph
lsp references <function> | code-mapper graph

# 3. Generate Go skeleton
code-mapper translate --from perl --to go --preserve-structure

# 4. LLM fills in logic
for each function:
  context = lsp_get_definition + lsp_get_callers
  llm_prompt = "Given Perl:\n{code}\nContext:{context}\nWrite Go equivalent"
```

### Automated Pipeline

1. **LSP Scanner** → Extract all symbols, deps, calls
2. **Graph Builder** → Visualize architecture
3. **LLM Translator** → Convert logic with context
4. **Test Generator** → Create comparison tests
5. **Validator** → Run both versions, compare

---

## Key Advantages

- **LSP gives precise structure** - No guessing imports/calls
- **LLM handles semantic translation** - Idiom conversion
- **Call graph prevents missed code** - 100% coverage guarantee
- **Incremental = testable** - Validate each layer independently
- **Dependency graph = parallelizable** - Multiple devs/LLM sessions can work simultaneously

---

## Risk Mitigation

### Challenges to Address

1. **Perl's dynamic nature**
   - LSP may miss runtime-generated code
   - Solution: Static analysis + runtime tracing

2. **CPAN dependencies**
   - Manual mapping required for obscure modules
   - Solution: Build CPAN→Go mapping database

3. **Regex complexity**
   - Some Perl regex won't translate cleanly to Go
   - Solution: Keep regex library or rewrite logic

4. **Global state**
   - Perl allows extensive global variables
   - Solution: Go requires explicit threading/context passing

---

## Implementation Roadmap

### Stage 1: Foundation
- [ ] Integrate Perl LSP into code-mapper
- [ ] Build dependency graph extraction
- [ ] Create call graph visualization

### Stage 2: Analysis Tools
- [ ] Symbol table builder
- [ ] Type inference engine
- [ ] Pattern matcher for Perl idioms

### Stage 3: Translation Engine
- [ ] Go skeleton generator
- [ ] LLM-based semantic translator
- [ ] Test harness generator

### Stage 4: Validation Suite
- [ ] Behavior comparison framework
- [ ] Performance benchmarking tools
- [ ] Coverage verification

### Stage 5: Production
- [ ] Full pipeline automation
- [ ] Documentation generator
- [ ] Migration playbook
