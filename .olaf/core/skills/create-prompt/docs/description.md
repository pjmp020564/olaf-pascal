# Create Prompt Skill

**Location**: `[id:skills_dir]create-prompt`

## Overview

The **Create Prompt** skill generates complete, self-contained skill structures with prompts following OLAF's established template and best practices. It automates the entire skill creation lifecycle, from initial requirements gathering to skill structure generation, manifest creation, registration in `my-prompts` competency, and optional competency index reindexing.

## Purpose

Creating high-quality, consistent prompts packaged as skills is essential for maintaining OLAF's effectiveness and reliability. This skill solves the challenge of ensuring all prompts follow the same structure, use imperative language consistently, include comprehensive error handling, and integrate seamlessly with the OLAF framework. It eliminates the guesswork from prompt engineering by providing a structured, validated approach that creates production-ready skills with proper manifests, documentation, and registration.

## When to Use

Use this skill whenever you need to create a new prompt as a standalone skill. It's particularly valuable when you want to:
- Create a complete skill structure with proper directory organization
- Ensure your prompt follows all OLAF standards (template + principles)
- Include proper error handling and validation automatically
- Generate schema-compliant skill manifests
- Automatically register your skill in the `my-prompts` competency
- Apply proven prompting principles consistently
- Get immediate discoverability through competency indexing

## Invocation

**Aliases**:
- `create prompt`
- `new prompt`
- `write prompt`
- `generate prompt`

**Protocol**: Propose-Confirm-Act

## Parameters

### Required Inputs
- **user_request**: The requirement or task description that the new prompt should address
- **prompt_name**: Desired name for the skill/prompt (3-4 words, kebab-case format matching `^[a-z]+(-[a-z]+){2,3}$`)

### Optional Inputs
None - all parameters are required for proper skill creation

### Context Requirements
- Access to OLAF skills directory structure (`[id:skills_dir]`)
- Read access to prompt templates (`/templates/prompt-template.md`, `/templates/prompting-principles.md`)
- Write access to skills directory for new skill creation
- Access to `my-prompts` competency manifest for registration
- Terminal access for timestamp generation and optional reindexing

## Output

**Deliverables**:
- Complete skill directory structure at `skills/[prompt_name]/`
- Schema-compliant skill manifest: `skills/[prompt_name]/skill-manifest.json`
- Main prompt file: `skills/[prompt_name]/prompts/[prompt_name].md`
- Documentation files:
  - `skills/[prompt_name]/docs/description.md`
  - `skills/[prompt_name]/docs/tutorial.md`
- Updated `my-prompts` competency manifest with new entry point
- Validation checklist confirming template and schema compliance
- Optional: Updated competency index (if user approves reindexing)

**Format**: Complete skill package with directory structure, JSON manifest, and Markdown files

## Examples

### Example 1: Creating a Code Analysis Skill

**Scenario**: You need a new skill that analyzes code complexity and suggests refactoring opportunities

**Command**:
```
create prompt
```

**Input**:
- user_request: "Analyze code complexity and suggest refactoring opportunities"
- prompt_name: "analyze-code-complexity"

**Result**: 
- Created complete skill structure at `skills/analyze-code-complexity/`
- Generated prompt with all required sections (Input Parameters, Process phases, Error Handling, Success Criteria)
- Created schema-compliant skill manifest with status "experimental" and exposure "internal"
- Generated description.md and tutorial.md documentation
- Registered in `my-prompts` competency manifest with entry point and aliases
- Offered to reindex competency collection for immediate discoverability

### Example 2: Creating a Documentation Generator Skill

**Scenario**: You want to create a skill that generates API documentation from code

**Command**:
```
new prompt
```

**Input**:
- user_request: "Generate API documentation from code comments and type definitions"
- prompt_name: "generate-api-docs"

**Result**: 
- Created skill package at `skills/generate-api-docs/` with complete directory structure
- Generated structured prompt with comprehensive input validation and multi-phase execution
- Created skill manifest validated against schema
- Generated step-by-step tutorial following template
- Updated `my-prompts` competency and reindexed collection
- Skill immediately available for use

## Related Skills & Competencies

- **Check Prompt Compliance**: Run this after creating a skill to validate it meets all quality standards
- **my-prompts Competency**: All user-created skills are automatically registered here for centralized management

## Tips & Best Practices

- Choose descriptive, action-oriented skill names that clearly indicate what the prompt does
- Keep skill names concise (3-4 words) to maintain readability and match the required pattern
- Review existing skills in `.olaf/[id:skills_dir]` before creating to avoid duplication
- Always approve the reindexing step to make your new skill immediately discoverable
- Use the Propose-Confirm-Act protocol to review the generated skill structure before saving
- Ensure your user_request is clear and specific to get the best prompt generation results
- User-created skills default to status "experimental" and exposure "internal" - appropriate for new skills

## Limitations

- Requires write access to the skills directory structure
- Skill name must follow kebab-case pattern with exactly 3-4 words
- Requires `my-prompts` competency to be installed (should be pre-installed)
- Generated prompts require human review for domain-specific logic accuracy
- Reindexing requires Python environment and access to `select_collection.py` script
- Skills are created as standalone packages, not directly embedded in other competencies

## Technical Details

**Status**: proven  
**Exposure**: kernel  
**Version**: 1.0.0  
**Created**: 2025-11-14  
**Maintainer**: xdlc prompt-engineers
