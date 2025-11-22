---
name: convert-prompt
description: Create a structured prompt from existing prompt file(s) using OLAF templates and principles
tags: [prompt, conversion, refactor, template, generation]
---

CRITICAL: Ensure the OLAF condensed framework is loaded and applied: <olaf-work-instructions>, <olaf-framework-validation>. If not loaded, read reference/.condensed/olaf-framework-condensed.md.

## Input Parameters
- existing_prompt_path (string | string[]): Source prompt file path(s) [REQUIRED]
- prompt_name (string): New prompt name in kebab-case, 3–4 words [REQUIRED]
- user_request (string): Extra requirements [OPTIONAL]

## User Interaction Protocol
- Use Propose-Confirm-Act for conversions (high-impact changes)

## Process1) Validation
   - Verify all source file paths exist (array supported)
   - Validate `prompt_name` matches `^[a-z]+(-[a-z]+){2,3}$`
   - Ensure `[id:skills_dir][prompt_name]/` does not already exist
   - Ensure `[id:skills_dir]convert-prompt/templates/prompt-template.md` and `[id:skills_dir]convert-prompt/templates/prompting-principles.md` are readable
   - Confirm `[id:competencies_dir]my-prompts/` exists

2) Source Analysis
   - Read and analyze all source files
   - Extract purpose, inputs, workflow, outputs, rules/constraints, success criteria, error handling
   - If multiple sources: identify common patterns, merge complementary parts, resolve conflicts, preserve best practices

3) Template & Principles Loading
   - Read `[id:skills_dir]convert-prompt/templates/prompt-template.md` and `[id:skills_dir]convert-prompt/templates/prompting-principles.md`
   - Generated prompt MUST follow the template and apply all principles

4) Skill Generation
   - Create: `[id:skills_dir][prompt_name]/{prompts,docs}/`
   - Save main prompt: `[id:skills_dir][prompt_name]/prompts/[prompt_name].md`
   - Create manifest: `[id:skills_dir][prompt_name]/skill-manifest.json` (validate against `[id:schemas_dir]olaf-skill-manifest.schema.json`)
   - Create docs: description.md and tutorial.md (use step-by-step tutorial template)

5) Registration (my-prompts)
   - Update my-prompts competency to register the new skill entry point (schema-compliant)

6) Validation
   - Verify 100% template/principles compliance, imperative language, error handling, success criteria
   - Schema validation passes; original intent preserved

7) Reindex (offer)
   - Offer to run the collection reindexing workflow to make the new entry discoverable

## Output Format
- Complete skill folder with prompts/, docs/, and skill-manifest.json
- Compliance checklist and brief comparison vs. source(s)
- Registration confirmation (my-prompts) and optional reindex offer

## Success Criteria
- Source(s) analyzed; `prompt_name` valid; directories created
- Prompt matches template and principles; manifest validates
- Original functionality preserved; improvements documented
- User approved via Propose-Confirm-Act; files saved correctly

## Error Handling
- Missing/invalid source path(s): request correct path(s)
- Invalid `prompt_name`: explain pattern and request a valid name
- Directory already exists: propose alternative name
- Missing templates/principles or schema: provide remediation steps
- Schema validation errors: show exact errors and request fixes

## Critical Requirements
- NEVER modify original source file(s)
- MUST use `[id:skills_dir]convert-prompt/templates/prompt-template.md` structure and apply ALL prompting principles
- MUST validate manifest against `[id:schemas_dir]olaf-skill-manifest.schema.json`
- Use imperative language consistently (You WILL / You MUST)
- Save prompt at `[id:skills_dir][prompt_name]/prompts/[prompt_name].md`
- Do not save without explicit user approval (Propose-Confirm-Act)
