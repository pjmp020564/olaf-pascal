# TODO - December 8, 2025

## Priority Tasks

### 0. Code Organization - Consolidate to olaf-code-mapper ✅
- [x] Analyze ALL work done in `code-mapper/` folder
- [x] Move ALL code and docs from `code-mapper/` to `olaf-code-mapper/`
- [x] Ensure nothing is lost in the migration
- [x] Update any path references in scripts
- [ ] Archive `code-mapper/` folder (optional cleanup)

### 1. Code Mapper - Tree-sitter & LSP Integration ✅
- [x] Ensure foundation supports Tree-sitter and LSP
- [ ] Update query impact tools to use Tree-sitter and LSP
- [ ] Update code-related tools to use Tree-sitter and LSP

### 2. Language-Specific Implementation (Priority Order)

#### Java (Primary Focus)
- [ ] Implement Tree-sitter integration for Java
- [ ] Implement LSP integration for Java
- [ ] Test and validate Java support

#### Markdown (Secondary)
- [ ] Work on Markdown support
- [ ] Experiment with OLAF prompts
- [ ] Test documentation workflows

#### Go (Tertiary)
- [ ] Implement Go support (OLAF CLI benefit)
- [ ] Validate control flow

### 3. LSP Integration - Refactor/STRAF CLI
- [ ] Investigate LSP integration approach for `straf-cli` command
- [ ] Design integration strategy

---

## Optional (If Time Permits)

### Language Expansion
- [ ] C support
- [ ] C++ support  
- [ ] JavaScript/TypeScript support
- [ ] Python support
- [ ] C# support

---

## Notes
- Focus on Java first to establish pattern
- Markdown and Go are next priorities
- Additional languages only if time available
