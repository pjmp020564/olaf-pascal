# Code Mapper Use Cases

This guide provides detailed workflows for the three main use cases of Code Mapper, each with example prompts you can use with AI assistants.

---

## 📚 Use Case 1: Documentation Generation

**Goal:** Generate comprehensive, accurate technical documentation for a codebase by automatically understanding its structure, dependencies, and relationships.

### Workflow

#### Step 1: Generate Foundation Files

```bash
python run.py --foundation <project_path> --output-dir ./analysis
```

This creates in the `./analysis` directory:
- `PROJECT_STRUCTURE.md` - Directory layout, languages, entry points
- `CODE_MAP.md` - Complete list of classes and functions
- `STRUCTURAL_FILES.md` - Infrastructure configs (Docker, K8s, CI/CD)

#### Step 2: Review Foundation Files

1. Open `./analysis/PROJECT_STRUCTURE.md` - Understand the overall layout
2. Open `./analysis/CODE_MAP.md` - Identify key classes and entry points
3. Open `./analysis/STRUCTURAL_FILES.md` - Learn about build/deploy setup

#### Step 3: Trace from Entry Point

```bash
# Find the main entry point from CODE_MAP.md, then:
python run.py --contextual-read "main.py:main" --show-related-code
```

#### Step 4: Follow Dependencies

```bash
# For each important class/function discovered:
python run.py --impact-query "module.py:ImportantClass"
python run.py --contextual-read "module.py:ImportantClass" --show-related-code
```

#### Step 5: Generate Documentation Artifacts

```bash
# Create markdown documentation
python run.py . --format markdown -o ARCHITECTURE.md

# Create JSON for further processing
python run.py . --format json -o code_structure.json

# Create dependency graph
python run.py . --format impact -o dependencies.txt
```

### Example Prompts for AI Assistants

#### Prompt 1: Initial Documentation Request

```
I need to generate technical documentation for this codebase. Please:

1. Run: python run.py --foundation . --output-dir ./analysis
2. Review the generated PROJECT_STRUCTURE.md, CODE_MAP.md, and STRUCTURAL_FILES.md in ./analysis
3. Identify the main entry points and core modules
4. Create a high-level architecture document that explains:
   - Overall system architecture
   - Key components and their responsibilities
   - Technology stack and infrastructure
   - Data flow and dependencies

Focus on creating documentation that a new developer could use to understand the system quickly.
```

#### Prompt 2: Deep Dive Documentation

```
Based on the foundation files, I want detailed documentation for the [SPECIFIC MODULE/COMPONENT]. Please:

1. Use --contextual-read to understand the main classes in this module
2. Use --impact-query to find all dependencies and usages
3. Document:
   - Purpose and responsibilities of each class
   - Public APIs and their usage
   - Internal dependencies
   - External dependencies (what uses this module)
   - Configuration and setup requirements

Output should be in markdown format suitable for developer documentation.
```

#### Prompt 3: End-to-End Flow Documentation

```
I need to document how [SPECIFIC FEATURE/WORKFLOW] works end-to-end. Please:

1. Start from the entry point in CODE_MAP.md
2. Use --contextual-read and --impact-query to trace the complete execution flow
3. Create a sequence diagram or flowchart showing:
   - Which modules are involved
   - Order of execution
   - Data transformations
   - External service calls
   - Error handling paths

Include code snippets for key decision points and transformations.
```

### Best Practices

- **Start with foundation** - Always generate foundation files first
- **Work top-down** - Start from entry points, drill down as needed
- **Capture context** - Use `--show-related-code` to include calling context
- **Keep it current** - Regenerate when code changes significantly
- **Version control** - Commit generated docs alongside code

---

## 🔧 Use Case 2: Refactoring Analysis

**Goal:** Safely plan and execute refactorings by understanding the complete impact of changes before making them.

### Workflow

#### Step 1: Identify Refactoring Target

```bash
# Find the class/function you want to refactor
python run.py . --format json | grep -i "TargetClass"

# Or search in CODE_MAP.md if foundation files exist
```

#### Step 2: Analyze Current Usage

```bash
# Find all places that use this symbol
python run.py --impact-query "module.py:TargetClass"
```

This shows:
- Which files import it
- Which functions call it
- Dependencies that would break

#### Step 3: Understand Implementation

```bash
# Read the current implementation with full context
python run.py --contextual-read "module.py:TargetClass" --show-related-code
```

This shows:
- What the class/function depends on
- How callers use it
- Type signatures and interfaces

#### Step 4: Analyze Dependencies

```bash
# Get complete dependency graph
python run.py . --format impact -o dependencies.txt
```

#### Step 5: Plan the Refactoring

Based on the analysis:
1. List all files that need changes
2. Identify interface contracts that must be preserved
3. Note any circular dependencies to break
4. Plan migration strategy for callers

#### Step 6: Execute and Verify

```bash
# After making changes, regenerate to verify
python run.py --foundation . --output-dir ./analysis

# Compare CODE_MAP.md before/after to ensure consistency
```

### Example Prompts for AI Assistants

#### Prompt 1: Refactoring Impact Assessment

```
I want to refactor [CLASS/FUNCTION] in [FILE]. Before making changes, please:

1. Run: python run.py --impact-query "[FILE]:[SYMBOL]"
2. Run: python run.py --contextual-read "[FILE]:[SYMBOL]" --show-related-code
3. Analyze and report:
   - How many files depend on this?
   - What are the current interfaces/contracts?
   - Are there any circular dependencies?
   - What's the risk level of this refactoring? (low/medium/high)
   - What's the recommended refactoring strategy?

Provide a detailed impact assessment before we proceed.
```

#### Prompt 2: Safe Refactoring Plan

```
I need to [DESCRIBE REFACTORING - e.g., "split this large class", "extract this interface", "rename this function"]. Please:

1. Use --impact-query to find all usages
2. Use --contextual-read to understand current implementation
3. Create a detailed refactoring plan that includes:
   - Step-by-step execution order
   - Files that need changes (in order)
   - Interface changes and migration strategy
   - Tests that need to be updated
   - Risk mitigation strategies
   - Rollback plan if issues arise

Ensure the plan maintains backward compatibility where possible.
```

#### Prompt 3: Dependency Cleanup Analysis

```
I want to clean up dependencies and remove unused code. Please:

1. Run: python run.py --foundation . --output-dir ./analysis
2. Analyze ./analysis/CODE_MAP.md to identify:
   - Classes/functions with no references in impact queries
   - Modules with circular dependencies
   - Dead code that can be safely removed
   - Overly complex dependency chains

For each issue found:
- Explain the problem
- Assess the safety of removal/refactoring
- Suggest the cleanup approach
- Provide the specific commands to execute

Prioritize by impact (remove dead code first, then simplify dependencies).
```

### Best Practices

- **Analyze first** - Never refactor without running impact analysis
- **Preserve interfaces** - Keep public APIs stable when possible
- **Document changes** - Update foundation files after refactoring
- **Test coverage** - Ensure tests exist for all affected code
- **Incremental changes** - Break large refactorings into smaller steps
- **Compare before/after** - Use CODE_MAP.md to verify structural changes

---

## 🎯 Use Case 3: Impact Analysis

**Goal:** Understand the blast radius of changes - know exactly what will be affected before modifying code.

### Workflow

#### Step 1: Identify What You Want to Change

```bash
# Find the symbol in the codebase
python run.py . --format json | grep -i "symbol_name"
```

#### Step 2: Run Impact Query

```bash
# See what depends on this symbol
python run.py --impact-query "file.py:SymbolName"
```

Output shows:
- Files that import it
- Functions that call it
- Reverse dependencies (dependency chain)

#### Step 3: Analyze Each Dependent

```bash
# For each dependent found, understand how it's used
python run.py --contextual-read "dependent.py:DependentClass" --show-related-code
```

#### Step 4: Check Transitive Dependencies

```bash
# Generate full dependency graph
python run.py . --format impact
```

Look for:
- Long dependency chains
- Circular dependencies
- High-impact files (many dependencies)

#### Step 5: Assess Risk Level

Based on the analysis:
- **Low risk**: 0-2 direct dependencies, no critical paths
- **Medium risk**: 3-10 dependencies, some test files
- **High risk**: 10+ dependencies, core infrastructure, no tests

### Example Prompts for AI Assistants

#### Prompt 1: Change Impact Assessment

```
I need to modify [FILE]:[FUNCTION/CLASS]. Before I make changes, please assess the impact:

1. Run: python run.py --impact-query "[FILE]:[SYMBOL]"
2. For each dependent file found, run: python run.py --contextual-read "[FILE]:[SYMBOL]"
3. Generate an impact report that includes:
   - Total number of files affected
   - Risk level (low/medium/high)
   - Critical paths (if any)
   - Required test coverage
   - Recommended testing strategy
   - Safe change approach

Highlight any dependencies in production-critical code paths.
```

#### Prompt 2: API Change Planning

```
I want to change the signature/behavior of [API/FUNCTION]. Please analyze:

1. Run --impact-query to find all callers
2. Run --contextual-read with --show-related-code for each caller
3. For this API change, determine:
   - Can we make it backward compatible?
   - How many callers need updates?
   - What's the migration path?
   - Are there any dangerous usage patterns?
   - What's the recommended deprecation strategy?

Provide a detailed plan for rolling out this change safely.
```

#### Prompt 3: Dependency Risk Analysis

```
I'm concerned about dependencies on [MODULE/LIBRARY]. Please analyze the risk:

1. Run: python run.py --foundation . --output-dir ./analysis
2. Use --impact-query to trace all usages of this module
3. Generate a risk report covering:
   - How deeply embedded is this dependency?
   - What would break if we removed/replaced it?
   - Are there alternative implementations available?
   - What's the cost/effort of removing this dependency?
   - Is this dependency in critical paths?

Recommend whether to: keep as-is, isolate/wrap, or remove/replace.
```

### Best Practices

- **Query before changing** - Always run impact analysis first
- **Follow the chain** - Check transitive dependencies, not just direct ones
- **Consider tests** - Changes often affect test files too
- **Check critical paths** - Some dependencies are more important than others
- **Document findings** - Save impact analysis results for team review
- **Re-verify after changes** - Run analysis again after modifications

---

## 🚀 Quick Reference

### Command Cheatsheet

```bash
# Foundation (always start here)
python run.py --foundation . --output-dir ./analysis

# Impact analysis
python run.py --impact-query "file.py:Symbol"

# Contextual reading
python run.py --contextual-read "file.py:Symbol" --show-related-code

# Full dependency graph
python run.py . --format impact

# Documentation output
python run.py . --format markdown -o docs.md
```

### When to Use Which Tool

| Question | Command |
|----------|---------|
| What's in this codebase? | `--foundation` |
| What uses this class? | `--impact-query` |
| How does this function work? | `--contextual-read` |
| What will break if I change this? | `--impact-query` + `--contextual-read` |
| How do I document this? | `--foundation` + `--format markdown` |
| What are all dependencies? | `--format impact` |

### Output Format Guide

- **`--foundation`** - Creates 3 markdown files (structure, code map, configs)
- **`--format json`** - Machine-readable, for tool integration
- **`--format markdown`** - Human-readable documentation
- **`--format text`** - Plain text, for simple overview
- **`--format impact`** - Dependency graph visualization

---

## 💡 Tips and Tricks

1. **Start broad, then narrow**: Use `--foundation` first, then drill down with specific queries
2. **Save your queries**: Document which commands you ran for reproducibility
3. **Compare snapshots**: Generate foundation files before/after major changes
4. **Automate repetitive analysis**: Script common impact queries for your team
5. **Integrate with CI/CD**: Auto-generate docs or run impact checks on PRs
6. **Use with AI assistants**: These prompts work great with GitHub Copilot, ChatGPT, Claude, etc.

---

## 📖 Additional Resources

- [README.md](README.md) - Main documentation
- [INSTALL.md](INSTALL.md) - Installation guide
- [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) - Code mapper's own structure
- [STRUCTURAL_FILES.md](STRUCTURAL_FILES.md) - Build and configuration details
