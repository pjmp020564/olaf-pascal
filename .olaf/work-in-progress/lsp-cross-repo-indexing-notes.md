# Cross-Repo Impact Analysis – Final Decision

**Date:** 2025-12-09  
**Status:** Decision taken – we are **not** pursuing LSP/SCIP/LSIF/Kythe further for this need.

## Problem

We need to understand **where and how a symbol is used across repos** (e.g. all usages of `FQContainer` in `desktopframework`, later across other repos) to support refactoring and the JavaFX → Angular migration.

The initial idea was to use full LSP/LSIF/SCIP/Kythe style semantic indexes for cross-repo references.

## Findings

- **LSP / jdtls**
  - Cross-module/cross-repo references remain unreliable, even with an aggregator POM.
  - Indexing is slow and sensitive to environment; adds a lot of operational complexity.

- **LSIF / SCIP / Kythe-style indexes**
  - We got `lsif-java` and `scip-java` running partially, but:
    - Tooling is brittle on Windows (batch/Java/launcher issues).
    - Requires Maven/Java/WSL/Docker plumbing just to generate indexes.
    - Still overkill for the immediate need: **find and inspect callers for migration planning**.

- **Tree-sitter based code-mapper tools** (`code-mapper` and `olaf-code-mapper`)
  - Already give us fast, language-agnostic structure:
    - `definitions`, `calls`, `imports` per file.
  - Two key commands are a good match for our workflow:
    - `run.py --contextual-read FILE:SYMBOL [--show-related-code]`
    - `run.py --impact-query FILE:SYMBOL [--use-lsp]`
  - For `FQContainer` we get:
    - Exact class definition location.
    - All importing files (e.g. `ActionButton`, `MemoryValidationActionButton`, `ModificationValidationActionButton`).
    - Internal dependencies (imports + calls) that show how central the class is.
  - With a small tweak to `find_callers` we avoid Java false positives like `theFQContainer`.

## Decision

We will **not** invest further in:

- jdtls-based cross-repo reference solutions.
- LSIF / SCIP / Kythe index generation and infrastructure.

Instead, we standardize on the following stack:

1. **Tree-sitter (code-mapper / olaf-code-mapper)** for fast structural analysis:
   - Build per-file maps of `definitions`, `calls`, `imports`.
   - Use:
     - `run.py --contextual-read FILE:SYMBOL` to understand a symbol, its dependencies, and nearby callers.
     - `run.py --impact-query FILE:SYMBOL` to list importers/callers and summarize impact.

2. **Simple Python orchestration** around these tools:
   - Scripts like `refactoring_impact.py` in `olaf-code-mapper` to:
     - Combine references, call trees, and affected files into a single report.
     - Output Markdown suitable for review and for feeding into an LLM.

3. **LLM as semantic filter and explainer**:
   - Use Tree-sitter results as a **superset of candidates** (all potential callers, related files).
   - Let the LLM:
     - Filter real runtime usages vs noise (tests, comments, helpers).
     - Explain responsibilities and migration impact.
     - Propose refactoring plans and test focus areas.

This combination (Tree-sitter + LLM + small Python tools) is **good enough** for:

- Finding and ranking callers and dependencies of key classes like `FQContainer`.
- Driving the JavaFX → Angular migration planning.
- Doing it without heavy indexing infrastructure or long startup times.

## Next Steps

- Incrementally improve Java heuristics in:
  - `impact_query.find_callers` (constructor calls, field types, generics).
  - `contextual_read.find_symbol_location` for Java class definitions.
- Add light wrappers/prompts to feed `contextual-read` + `impact-query` output into an LLM for:
  - Caller filtering.
  - Migration-focused explanations and summaries.

The focus from now on is **Tree-sitter + LLM**, not LSP index plumbing.
