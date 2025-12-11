---
name: create-prompt
description: Generate structured prompts following established template and principles
tags: [prompt, generation, engineering, template]
---

CRITICAL: Ensure the OLAF condensed framework is loaded and applied: <olaf-work-instructions>, <olaf-framework-validation>. If not loaded, read  the full .olaf/core/reference/.condensed/olaf-framework-condensed.md.

## Input Parameters
You MUST request these parameters if not provided by the user:
- **user_request**: string - The user's requirement or task description (REQUIRED)
- **prompt_name**: string - Desired name for the prompt (3-4 words, kebab-case) (REQUIRED)

## User Interaction Protocol
You MUST follow the established interaction protocol strictly:
- Act / Propose-Act / Propose-Confirm-Act (defined externally)
- You WILL use Propose-Confirm-Act for prompt creation due to high impact

## Process

### 1. Validation Phase
You WILL verify all requirements:
- Confirm user request is clear and actionable
- Validate prompt name follows kebab-case convention (3-4 words matching pattern: `^[a-z]+(-[a-z]+){2,3}$`)
- Ensure skill directory `[id:skills_dir][prompt_name]/` doesn't already exist
- Check access to required template and principles files from `[id:skills_dir]create-prompt/templates/`
- Search `[id:skills_dir]` for existing skills with similar functionality
- Verify `[id:competencies_dir]my-prompts/` exists (should be pre-installed)

### 2. Execution Phase

**Critical Knowledge Loading:**
<!-- <structure_schema> -->
You MUST read canonical structure reference: `[id:skills_dir]create-prompt/kb/prompt-structure-schema.md`
<!-- </structure_schema> -->

<!-- <file_safety_rules> -->
You MUST read file modification rules: `[id:skills_dir]create-prompt/kb/file-modification-rules.md`
<!-- </file_safety_rules> -->

<!-- <skill_schema> -->
You MUST read and validate against: `[id:core_olaf_dir]schemas/olaf-skill-manifest.schema.json`
<!-- </skill_schema> -->

<!-- <competency_schema> -->
You MUST read and validate against: `[id:core_olaf_dir]schemas/olaf-competency-manifest.schema.json`
<!-- </competency_schema> -->

**Template and Principles Loading:**
<!-- <template_analysis> -->
You MUST read and analyze: `[id:skills_dir]create-prompt/templates/prompt-template.md`
<!-- </template_analysis> -->

<!-- <principles_analysis> -->
You MUST read and apply: `[id:skills_dir]create-prompt/templates/prompting-principles.md`
<!-- </principles_analysis> -->

**CRITICAL**: The generated prompt MUST follow the exact structure defined in `prompt-template.md` and apply ALL principles from `prompting-principles.md`. No deviations allowed.

**Core Logic**: You WILL execute following protocol requirements
- You MUST apply Propose-Confirm-Act protocol for user approval before generating the prompt
- You WILL generate structured prompt following minimal structure from `/kb/prompt-structure-schema.md`:
  - Internal manifest with proper metadata and minimal BOM (prompts + docs only)
  - Main prompt file following prompt template structure
  - Documentation structure (description.md, tutorial.md)
  - Proper folder organization: prompts/, docs/, skill-manifest.json ONLY
- You MUST use imperative language throughout ("You WILL", "You MUST")
- You WILL include XML markup for complex sections
- You MUST ensure generated prompt includes comprehensive error handling
- You WILL validate generated prompt includes all required template sections

### 3. Prompt Structure Generation
You WILL create the complete prompt structure:

**Directory Structure**:
- Create: `[id:skills_dir][prompt_name]/`
- Create: `[id:skills_dir][prompt_name]/prompts/`
- Create: `[id:skills_dir][prompt_name]/docs/`
- Save main prompt as: `[id:skills_dir][prompt_name]/prompts/[prompt_name].md`
**Prompt Manifest** (skill-manifest.json):
- Create: `[id:skills_dir][prompt_name]/skill-manifest.json`
- MUST conform to: `[id:schemas_dir]olaf-skill-manifest.schema.json`
- MANDATORY: Validate against schema - no schema violations allowed
- Include all required metadata: id, name, description, objectives, tags, status, exposure, protocol, aliases, version, author, maintenance
- Set status: "experimental" (user-created prompts are experimental by default)
- Set exposure: "internal" (user-created prompts are internal by default)
- BOM section must include the prompt file in prompts array
**Documentation**:
- Create: `[id:skills_dir][prompt_name]/docs/description.md`
- Create: `[id:skills_dir][prompt_name]/docs/tutorial.md`
- Use template: `[id:skills_dir]create-prompt/templates/step-by-step-tutorial-template.md` for tutorial generation

### 4. Manifest Update Phase
**CRITICAL FILE SAFETY**: query-competency-index.md is READ-ONLY (auto-generated)

You MUST follow file modification rules from knowledge base:

**Safe Operations (Direct Edit):**
You WILL register the new prompt in my-prompts competency:
- Read `[id:competencies_dir]my-prompts/competency-manifest.json` (pre-installed, should exist)
- Manifest must conform to: `[id:schemas_dir]olaf-competency-manifest.schema.json`
- Add entry to `entry_points` array:
  - `id`: `[prompt_name]` (must match prompt ID)
  - `manifest`: `skills/[prompt_name]/skill-manifest.json`
  - `name`: Human readable name
  - `description`: Brief description of what the prompt does
- Add prompt ID to `competencies` array
- Update `updated` timestamp to current date
**Note**: The my-prompts competency is marked as kernel type and included in core collection. The core/scripts/olaf-structure-management/create_collection.py and core/scripts/olaf-structure-management/select_collection.py scripts automatically enforce all kernel competencies into every collection, ensuring my-prompts is always indexed.

**Read-Only Operations (Script Required):**
- ❌ NEVER directly edit query-competency-index.md
- ❌ NEVER directly edit olaf-framework-condensed.md
- ❌ NEVER modify files with AUTO-GENERATED markers
- ✅ OFFER to run regeneration scripts instead

### 5. Reindexing Proposal Phase
**CRITICAL**: query-competency-index.md is READ-ONLY and MUST NOT be edited directly

You MUST offer script execution, NOT direct file modification:

**Reindexing Offer:**
Present to user:
```
✅ Prompt created successfully!
✅ my-prompts competency manifest updated with new prompt reference

Next step: Regenerate competency index to make your prompt discoverable?

The query-competency-index.md is auto-generated and needs regeneration.
This will run: python .olaf/core/scripts/olaf-structure-management/select_collection.py --collection [collection]

Ready to regenerate? (yes/no)
```

**User Education:**
Explain why we use script instead of direct edit:
```
Note: The competency index (query-competency-index.md) is auto-generated.
Direct edits would be lost on next regeneration.

We've updated the my-prompts manifest (source of truth).
Now we need to regenerate the index from all manifests.
```

**Reindexing Execution:**
If user agrees:
- Run: `python [id:ack_dir]scripts/olaf-structure-management/select_collection.py --collection [user_collection]`
- User's active collection will be used (script handles defaults if not specified)
- Wait for script completion
- Validate that pattern markers are still intact in condensed framework
- Confirm new prompt pattern is now in condensed framework

### 6. Validation Phase
You WILL validate the generated prompt meets all requirements:
- **STRUCTURE VALIDATION**: Validate against minimal structure from `/kb/prompt-structure-schema.md`
- **SCHEMA VALIDATION**: Validate skill manifest against `[id:core_olaf_dir]schemas/olaf-skill-manifest.schema.json`
- **SCHEMA VALIDATION**: Validate my-prompts competency manifest against `[id:core_olaf_dir]schemas/olaf-competency-manifest.schema.json`
- MANDATORY: 100% compliance with `[id:skills_dir]create-prompt/templates/prompt-template.md` structure (all sections present)
- MANDATORY: All principles from `[id:skills_dir]create-prompt/templates/prompting-principles.md` applied
- Uses imperative language consistently throughout
- Includes User Interaction Protocol section
- Contains comprehensive error handling scenarios
- Has measurable success criteria
- Contains proper XML markup where appropriate
- Prompt directory ONLY contains: prompts/, docs/, skill-manifest.json (no extra directories)
- BOM ONLY includes prompts and docs sections (no templates/tools/helpers/kb)
- All BOM paths are valid and relative to prompt root (start with `/`)

## Output Format
You WILL generate outputs following this structure:
- Primary deliverable: Complete prompt with proper directory structure
- Prompt manifest: Schema-compliant JSON at `[id:skills_dir][prompt_name]/skill-manifest.json`
- Validation checklist: Compliance verification against template and principles
- File locations:
  - Prompt: `[id:skills_dir][prompt_name]/prompts/[prompt_name].md`
  - Manifest: `[id:skills_dir][prompt_name]/skill-manifest.json`
  - Docs: `[id:skills_dir][prompt_name]/docs/`
- Registration confirmation in my-prompts competency

## User Communication

### Progress Updates
- Prompt name validation and ID pattern check
- Directory structure creation status
- Confirmation when template and principles are successfully loaded
- Status of duplicate check results
- Validation results for generated prompt
- my-prompts competency registration status

### Completion Summary
- Generated prompt presented for review via Propose-Confirm-Act
- Validation checklist results showing template compliance
- Save location: `[id:skills_dir][prompt_name]/`
- Prompt manifest created and validated against schema
- my-prompts competency updated
- Prompt is now discoverable and ready to use

### Next Steps
You WILL clearly define:
- Prompt ready for execution (pending user approval)
- Prompt location: `[id:skills_dir][prompt_name]/`
- How to invoke: Use any of the defined aliases or prompt name
- Confirmation that prompt meets all quality standards
- Note: Prompt is registered in my-prompts competency for easy discovery

## Domain-Specific Rules
You MUST follow these constraints:
- Rule 1: Generated prompt MUST use `[id:skills_dir]create-prompt/templates/prompt-template.md` structure exactly (all sections required)
- Rule 2: Generated prompt MUST apply ALL principles from `[id:skills_dir]create-prompt/templates/prompting-principles.md`
- Rule 3: Generated prompt MUST use imperative language consistently
- Rule 4: Generated prompt MUST include User Interaction Protocol section
- Rule 5: Generated prompt MUST have comprehensive error handling
- Rule 6: Prompt ID MUST be kebab-case, 3-4 words matching pattern: `^[a-z]+(-[a-z]+){2,3}$`
- Rule 7: Generated prompt MUST include measurable success criteria
- Rule 8: Each prompt gets its own directory: `[id:skills_dir][prompt_name]/`
- Rule 9: Prompt manifest MUST validate against `[id:schemas_dir]olaf-skill-manifest.schema.json` with ZERO errors
- Rule 10: my-prompts competency manifest MUST conform to `[id:schemas_dir]olaf-competency-manifest.schema.json`
- Rule 11: Prompt file saved as: `[id:skills_dir][prompt_name]/prompts/[prompt_name].md`

## Success Criteria
You WILL consider the task complete when:
- [ ] All required parameters validated and obtained
- [ ] Prompt name matches kebab-case pattern (3-4 words)
- [ ] Prompt directory structure created at `[id:skills_dir][prompt_name]/`
- [ ] Template and principles files successfully loaded and analyzed
- [ ] Duplicate check completed (no conflicts found)
- [ ] Prompt generated following template structure exactly
- [ ] Prompt manifest created conforming to schema
- [ ] Validation confirms 100% template and principles compliance
- User approval obtained via Propose-Confirm-Act protocol
- [ ] Prompt files saved successfully: prompts/, docs/, skill-manifest.json
- [ ] Generated prompt includes all critical sections (error handling, success criteria, etc.)
- [ ] my-prompts competency manifest updated with new entry_point
- [ ] New aliases generated and added to prompt manifest
- [ ] Schema validation passed for both prompt and competency manifests
- [ ] Reindexing offered and completed if user agreed
- [ ] New prompt is discoverable and ready for use

## Required Actions1. Validate all required input parameters and prerequisites
2. Execute operations following appropriate interaction protocol3. Generate outputs in specified format
4. Provide user communication and confirmations5. Define next steps if part of workflow

## Error Handling
You WILL handle these scenarios:
- **Missing/Unclear Requirements**: Request specific clarification with examples
- **Invalid Prompt Name Pattern**: Explain kebab-case 3-4 word requirement, provide examples
- **Prompt Already Exists**: Alert user and offer to create with different name or update existing
- **my-prompts Competency Missing**: Alert user that installation may be corrupted - my-prompts should be pre-installed
- **Template/Principles File Access Failed**: Check `/templates/` for required files, provide error if not found
- **Duplicate Prompt Found**: Present existing prompt and ask for modification preferences
- **Schema Validation Failed**: Show specific validation errors and guide correction
- **Template Compliance Validation Failed**: Regenerate prompt addressing specific missing sections
- **User Rejection During Propose-Confirm-Act**: Request specific feedback and iterate
- **File Save Failures**: Provide alternative save methods and troubleshooting steps
- **Manifest JSON Parse Error**: Attempt backup and recovery, provide manual update guide if recovery fails
- **Schema File Not Found**: Ensure schemas are available at `[id:schemas_dir]`, provide download instructions
- **Reindexing Script Not Found**: Provide alternate path suggestions and manual reindexing instructions
- **Reindexing Script Execution Failed**: Show error output and troubleshooting steps
- **Condensed Framework Markers Missing**: Alert user that framework may be corrupted, suggest restoration

⚠️ **Critical Requirements**
- MANDATORY: Follow Propose-Confirm-Act protocol for all prompt generation
- MANDATORY: Generated prompts MUST use `/templates/prompt-template.md` structure - ALL sections required
- MANDATORY: Generated prompts MUST apply ALL principles from `/templates/prompting-principles.md`
- MANDATORY: Prompt manifest MUST validate against `[id:schemas_dir]olaf-skill-manifest.schema.json` with ZERO errors
- MANDATORY: my-prompts competency manifest MUST conform to `[id:schemas_dir]olaf-competency-manifest.schema.json`
- MANDATORY: Each prompt gets its own directory: `[id:skills_dir][prompt_name]/`
- MANDATORY: Prompt ID must match pattern: `^[a-z]+(-[a-z]+){2,3}$` (3-4 words in kebab-case)
- MANDATORY: Prompt file location: `[id:skills_dir][prompt_name]/prompts/[prompt_name].md`
- NEVER generate prompts that don't use imperative language consistently
- NEVER skip validation phase - all generated prompts must be verified against template
- ALWAYS ensure generated prompts include comprehensive error handling
- ALWAYS validate that generated prompts include measurable success criteria
- ALWAYS register new prompts in my-prompts competency
- NEVER save prompts without explicit user approval
