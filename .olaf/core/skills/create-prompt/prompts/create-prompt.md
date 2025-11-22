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

### 2. Template and Principles Loading
<!-- <template_analysis> -->
You MUST read and analyze: `[id:skills_dir]create-prompt/templates/prompt-template.md`
<!-- </template_analysis> -->

<!-- <principles_analysis> -->
You MUST read and apply: `[id:skills_dir]create-prompt/templates/prompting-principles.md`
<!-- </principles_analysis> -->

**CRITICAL**: The generated prompt MUST follow the exact structure defined in `prompt-template.md` and apply ALL principles from `prompting-principles.md`. No deviations allowed.

You MUST apply Propose-Confirm-Act protocol for user approval before generating the skill.

### 3. Skill Structure Generation
You WILL create the complete skill structure:

**Directory Structure**:
- Create: `[id:skills_dir][prompt_name]/`
- Create: `[id:skills_dir][prompt_name]/prompts/`
- Create: `[id:skills_dir][prompt_name]/docs/`
- Save main prompt as: `[id:skills_dir][prompt_name]/prompts/[prompt_name].md`
**Skill Manifest**:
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
You WILL register the new skill in my-prompts competency:
- Read `[id:competencies_dir]my-prompts/competency-manifest.json` (pre-installed, should exist)
- Manifest must conform to: `[id:schemas_dir]olaf-competency-manifest.schema.json`
- Add entry to `entry_points` array:
  - `id`: `[prompt_name]` (must match skill ID)
  - `manifest`: `skills/[prompt_name]/skill-manifest.json`
  - `name`: Human readable name
  - `description`: Brief description of what the skill does
- Add skill ID to `competencies` array
- Update `updated` timestamp to current date
**Note**: The my-prompts competency is marked as kernel type and included in core collection. The create_collection.py and select_collection.py scripts automatically enforce all kernel competencies into every collection, ensuring my-prompts is always indexed.

### 5. Reindexing Proposal Phase
You MUST offer to update the competency index after manifest is modified:

**Reindexing Offer:**
Present to user:
```
✅ Prompt created and manifest updated!

Next step: Update your competency index to make this prompt discoverable?

The competency index needs to be regenerated to include the new prompt in:
- Query competency index

RECOMMENDED for immediate access.

Ready to reindex? (yes/no)
```

**Reindexing Execution:**
If user agrees:
- Run: `python [id:ack_dir]scripts/select_collection.py --collection [user_collection]`
- User's active collection will be used (script handles defaults if not specified)
- Wait for script completion
- Validate that pattern markers are still intact in condensed framework
- Confirm new prompt pattern is now in condensed framework

### 6. Validation Phase
You WILL validate the generated prompt meets all requirements:
- MANDATORY: 100% compliance with `[id:skills_dir]create-prompt/templates/prompt-template.md` structure (all sections present)
- MANDATORY: All principles from `[id:skills_dir]create-prompt/templates/prompting-principles.md` applied
- Uses imperative language consistently throughout
- Includes User Interaction Protocol section
- Contains comprehensive error handling scenarios
- Has measurable success criteria
- Contains proper XML markup where appropriate
- MANDATORY: Skill manifest validates against `[id:schemas_dir]olaf-skill-manifest.schema.json` with zero errors

## Output Format
You WILL generate outputs following this structure:
- Primary deliverable: Complete skill with proper directory structure
- Skill manifest: Schema-compliant JSON at `[id:skills_dir][prompt_name]/skill-manifest.json`
- Validation checklist: Compliance verification against template and principles
- File locations:
  - Prompt: `[id:skills_dir][prompt_name]/prompts/[prompt_name].md`
  - Manifest: `[id:skills_dir][prompt_name]/skill-manifest.json`
  - Docs: `[id:skills_dir][prompt_name]/docs/`
- Registration confirmation in my-prompts competency

## User Communication

### Progress Updates
- Skill name validation and ID pattern check
- Directory structure creation status
- Confirmation when template and principles are successfully loaded
- Status of duplicate check results in skills directory
- Validation results for generated skill
- my-prompts competency registration status

### Completion Summary
- Generated skill presented for review via Propose-Confirm-Act
- Validation checklist results showing template compliance
- Save location: `[id:skills_dir][prompt_name]/`
- Skill manifest created and validated against schema
- my-prompts competency updated
- Skill is now discoverable and ready to use

### Next Steps
You WILL clearly define:
- Skill ready for execution (pending user approval)
- Skill location: `[id:skills_dir][prompt_name]/`
- How to invoke: Use any of the defined aliases or skill name
- Confirmation that skill meets all quality standards
- Note: Skill is registered in my-prompts competency for easy discovery

## Domain-Specific Rules
You MUST follow these constraints:
- Rule 1: Generated prompt MUST use `[id:skills_dir]create-prompt/templates/prompt-template.md` structure exactly (all sections required)
- Rule 2: Generated prompt MUST apply ALL principles from `[id:skills_dir]create-prompt/templates/prompting-principles.md`
- Rule 3: Generated prompt MUST use imperative language consistently
- Rule 4: Generated prompt MUST include User Interaction Protocol section
- Rule 5: Generated prompt MUST have comprehensive error handling
- Rule 6: Skill ID MUST be kebab-case, 3-4 words matching pattern: `^[a-z]+(-[a-z]+){2,3}$`
- Rule 7: Generated prompt MUST include measurable success criteria
- Rule 8: Each skill gets its own directory: `[id:skills_dir][prompt_name]/`
- Rule 9: Skill manifest MUST validate against `[id:schemas_dir]olaf-skill-manifest.schema.json` with ZERO errors
- Rule 10: my-prompts competency manifest MUST conform to `[id:schemas_dir]olaf-competency-manifest.schema.json`
- Rule 11: Prompt file saved as: `[id:skills_dir][prompt_name]/prompts/[prompt_name].md`

## Success Criteria
You WILL consider the task complete when:
- [ ] All required parameters validated and obtained
- [ ] Skill name matches kebab-case pattern (3-4 words)
- [ ] Skill directory structure created at `[id:skills_dir][prompt_name]/`
- [ ] Template and principles files successfully loaded and analyzed
- [ ] Duplicate check completed in skills directory (no conflicts found)
- [ ] Skill generated following template structure exactly
- [ ] Skill manifest created conforming to schema
- [ ] Validation confirms 100% template and principles compliance
- User approval obtained via Propose-Confirm-Act protocol
- [ ] Skill files saved successfully: prompts/, docs/, skill-manifest.json
- [ ] Generated skill includes all critical sections (error handling, success criteria, etc.)
- [ ] my-prompts competency manifest updated with new entry_point
- [ ] New aliases generated and added to skill manifest
- [ ] Schema validation passed for both skill and competency manifests
- [ ] Reindexing offered and completed if user agreed
- [ ] New skill is discoverable and ready for use

## Required Actions1. Validate all required input parameters and prerequisites
2. Execute operations following appropriate interaction protocol3. Generate outputs in specified format
4. Provide user communication and confirmations5. Define next steps if part of workflow

## Error Handling
You WILL handle these scenarios:
- **Missing/Unclear Requirements**: Request specific clarification with examples
- **Invalid Skill Name Pattern**: Explain kebab-case 3-4 word requirement, provide examples
- **Skill Directory Already Exists**: Alert user and offer to create with different name or update existing
- **my-prompts Competency Missing**: Alert user that installation may be corrupted - my-prompts should be pre-installed
- **Template/Principles File Access Failed**: Check `/templates/` for required files, provide error if not found
- **Duplicate Skill Found**: Present existing skill and ask for modification preferences
- **Schema Validation Failed**: Show specific validation errors and guide correction
- **Template Compliance Validation Failed**: Regenerate skill addressing specific missing sections
- **User Rejection During Propose-Confirm-Act**: Request specific feedback and iterate
- **File Save Failures**: Provide alternative save methods and troubleshooting steps
- **Manifest JSON Parse Error**: Attempt backup and recovery, provide manual update guide if recovery fails
- **Schema File Not Found**: Ensure schemas are available at `[id:schemas_dir]`, provide download instructions
- **Reindexing Script Not Found**: Provide alternate path suggestions and manual reindexing instructions
- **Reindexing Script Execution Failed**: Show error output and troubleshooting steps
- **Condensed Framework Markers Missing**: Alert user that framework may be corrupted, suggest restoration

⚠️ **Critical Requirements**
- MANDATORY: Follow Propose-Confirm-Act protocol for all skill generation
- MANDATORY: Generated prompts MUST use `/templates/prompt-template.md` structure - ALL sections required
- MANDATORY: Generated prompts MUST apply ALL principles from `/templates/prompting-principles.md`
- MANDATORY: Skill manifest MUST validate against `[id:schemas_dir]olaf-skill-manifest.schema.json` with ZERO errors
- MANDATORY: my-prompts competency manifest MUST conform to `[id:schemas_dir]olaf-competency-manifest.schema.json`
- MANDATORY: Each skill gets its own directory: `[id:skills_dir][prompt_name]/`
- MANDATORY: Skill ID must match pattern: `^[a-z]+(-[a-z]+){2,3}$` (3-4 words in kebab-case)
- MANDATORY: Prompt file location: `[id:skills_dir][prompt_name]/prompts/[prompt_name].md`
- NEVER generate skills that don't use imperative language consistently
- NEVER skip validation phase - all generated skills must be verified against template
- ALWAYS ensure generated skills include comprehensive error handling
- ALWAYS validate that generated skills include measurable success criteria
- ALWAYS register new skills in my-prompts competency
- NEVER save skills without explicit user approval
