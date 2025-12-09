# md-docs-compliance-checker

Markdown / skill template compliance checker.

## Current implementation

- Focused on **OLAF skill prompts** under `.olaf/core/skills/*/prompts/*.md`.
- Logic lives in `main.py` (moved from `code-mapper/analyze_skill_compliance.py`).
- Uses **simple text parsing**:
  - Reads frontmatter `---` block and checks required keys: `name`, `description`, `tags`.
  - Scans lines for `##` and `###` headings.
  - Compares against hard-coded template:
    - Required sections: `Input Parameters`, `User Interaction Protocol`, `Process`, `Output Format`, `User Communication`.
    - Required subsections under `Process`: `Validation Phase`, `Execution Phase`.
- Outputs:
  - Human-readable report to stdout.
  - JSON report at `.olaf/core/scripts/code-mapper/skill_compliance_report.json`.

## Future direction: Tree-sitter Markdown + template specs

We want this tool to become **template-agnostic** and reusable for any Markdown document family (skills, workflows, standards, etc.). To get there:

### Tree-sitter Markdown grammars to consider

These are candidate grammars we looked at:

- `tree-sitter-grammars/tree-sitter-markdown`
  - GitHub: https://github.com/tree-sitter-grammars/tree-sitter-markdown
  - Split into two grammars:
    - `tree-sitter-markdown` (block structure: headings, lists, code blocks, etc.)
    - `tree-sitter-markdown-inline` (inline: links, emphasis, code spans, etc.)
  - Actively maintained; good default choice for CommonMark / GFM-style Markdown.

- `ikatyang/tree-sitter-markdown`
  - GitHub: https://github.com/ikatyang/tree-sitter-markdown
  - Older grammar used by several editors; less active but still a reference.

(We will likely standardize on the `tree-sitter-grammars/tree-sitter-markdown` variant.)

### Planned architecture

Goal: **given a Markdown template spec, validate many files against it.**

- **Template spec (external, not hard-coded):**
  - Store in YAML/JSON, e.g. `templates/skill-template.yaml`, `templates/workflow-template.yaml`.
  - Describe:
    - Required frontmatter keys.
    - Required and optional headings (by level and text or pattern).
    - Optional constraints (order, allowed duplicates, etc.).

- **Parser layer:**
  - Wrap Tree-sitter Markdown grammar in a small `MarkdownParser` helper that returns:

    ```python
    ParsedDoc = {
      "frontmatter": {...},
      "headings": [
        {"level": 2, "title": "Input Parameters", "line": 23},
        ...
      ],
      # later: links, code blocks, etc.
    }
    ```

- **Compliance engine:**
  - Generic function like:

    ```python
    def check_markdown_compliance(file_path: Path,
                                  template: TemplateSpec,
                                  parser: MarkdownParser) -> ComplianceResult:
        ...
    ```

  - Computes a score and lists missing frontmatter/sections/subsections, independent of any specific template.

- **CLI:**
  - `python -m md_docs_compliance_checker --template templates/skill-template.yaml --root .olaf/core/skills`.
  - Later: support multiple templates in one run.

## Notes

- For now, `main.py` is still hard-coded to the skill template; treat it as a **seed** for a more general md-docs compliance checker.
- When we start the Tree-sitter integration, re-use the existing `code-mapper` Tree-sitter infrastructure (if available) instead of rolling our own bindings.
