````markdown
# Create Prompt: Step-by-Step Tutorial

**How to Execute the "Create Prompt" Skill**

This tutorial shows exactly how to generate a complete skill structure with a new structured prompt following OLAF template and best practices.

## Prerequisites

- OLAF framework installed and configured
- Access to OLAF skills directory (`[id:skills_dir]`)
- Write permissions to skills directory
- Access to `my-prompts` competency (pre-installed)
- Terminal access for timestamp generation and optional reindexing
- Understanding of the task your prompt will address

## Step-by-Step Instructions

### Step 1: Invoke the Create Prompt Skill
**User Action:**
1. Open your IDE with OLAF workspace loaded
2. Activate the chat or command interface
3. Type one of the skill aliases:
```
create prompt
```

**System Response:**
The skill activates and displays:
- Welcome message
- Overview of the skill creation process
- Request for first required parameter (user_request)

### Step 2: Provide User Request
**User Action:** Describe what your new prompt should accomplish

**Example - we used:**
```
Create a prompt that analyzes code complexity and suggests refactoring opportunities
```

**Provide Requirements:**
- **Purpose**: Clear description of what the prompt will do
- **Scope**: What the prompt should and shouldn't handle
- **Expected outcome**: What deliverable the prompt will produce

**System Response:**
- Acknowledges and validates your request
- Proceeds to next parameter
- May ask clarifying questions if request is ambiguous

### Step 3: Specify Skill/Prompt Name
**User Action:** Provide a descriptive name following OLAF conventions

**Format Requirements:**
- **kebab-case** format (lowercase with hyphens)
- **Exactly 3-4 words** (pattern: `^[a-z]+(-[a-z]+){2,3}$`)
- **Action-oriented** (starts with a verb)

**Example - we used:**
```
analyze-code-complexity
```

**System Response:**
- Validates name format (kebab-case, 3-4 words pattern)
- Checks if skill directory already exists in `skills/`
- Confirms name acceptance and uniqueness

### Step 4: Validation and Template Loading
**What System Does:**
- Checks `[id:skills_dir]` for duplicate skill names
- Verifies `my-prompts` competency exists (should be pre-installed)
- Loads `/templates/prompt-template.md` for structure
- Loads `/templates/prompting-principles.md` for best practices
- Prepares skill directory structure

**You Should See:** 
- Duplicate check confirmation (no conflicts)
- Template loading confirmation
- Ready to generate message

### Step 5: Review Generated Skill Structure
**What System Does:**
- Generates complete skill directory structure:
  - `skills/[prompt_name]/`
  - `skills/[prompt_name]/prompts/`
  - `skills/[prompt_name]/docs/`
- Creates main prompt file with all required sections:
  - YAML frontmatter with metadata
  - Input Parameters with validation
  - User Interaction Protocol
  - Multi-phase Process workflow
  - Comprehensive Error Handling
  - Measurable Success Criteria
  - Output Format specification
- Creates skill manifest (`skill-manifest.json`):
  - Validates against `olaf-skill-manifest.schema.json`
  - Sets status: "experimental" (default for user-created skills)
  - Sets exposure: "internal" (default for user-created skills)
  - Includes BOM with prompts array
- Generates documentation files:
  - `docs/description.md`
  - `docs/tutorial.md` (using step-by-step template)

**User Action:**
1. Review the complete skill structure
2. Check prompt file has all required sections
3. Verify skill manifest is schema-compliant
4. Confirm documentation is generated
5. Validate error handling scenarios are comprehensive

**You Should See:** Complete skill package displayed for review with Propose-Confirm-Act protocol options

### Step 6: Approve or Request Changes
**User Action:** Using Propose-Confirm-Act protocol

**Option A - Approve:**
```
approve
```

**Option B - Request Changes:**
```
Please add more specific error handling for API timeouts
```

**System Response:**
- If approved: Saves complete skill structure to `skills/[prompt_name]/`
  - Prompt file: `skills/[prompt_name]/prompts/[prompt_name].md`
  - Manifest: `skills/[prompt_name]/skill-manifest.json`
  - Docs: `skills/[prompt_name]/docs/description.md` and `tutorial.md`
- If changes requested: Applies modifications and re-presents for approval
- Confirms all files created with full paths

### Step 7: Review my-prompts Competency Registration
**What System Does:**
- Opens `my-prompts/competency-manifest.json`
- Adds new entry to `entry_points` array:
  - `id`: skill name (e.g., "analyze-code-complexity")
  - `manifest`: path to skill manifest
  - `name`: human-readable display name
  - `description`: brief description
- Adds skill ID to `competencies` array
- Updates `updated` timestamp
- Validates against `olaf-competency-manifest.schema.json`
- Saves updated manifest

**You Should See:** 
- my-prompts competency registration summary
- New entry point details
- Generated aliases for natural language invocation
- Confirmation of successful registration

**Note:** The my-prompts competency is kernel-type and included in core collection, ensuring your skill is automatically indexed in every collection.

### Step 8: Approve Competency Index Reindexing (Optional)
**User Action:** When prompted, decide whether to reindex

**Recommendation:** Always approve for immediate discoverability

```
yes
```

**What System Does:**
- Executes: `python [competencies_dir]/prompt-engineer/scripts/select_collection.py --collection [user_collection]`
- Regenerates competency index for active collection
- Updates query index with new skill
- Validates pattern markers in condensed framework
- Makes skill immediately discoverable

**You Should See:** 
- Reindexing progress messages
- Script execution confirmation
- Success notification
- New skill now available for invocation

## Verification Checklist

✅ **Skill directory created** at `skills/[prompt_name]/`
✅ **Prompt file created** at `skills/[prompt_name]/prompts/[prompt_name].md`
✅ **Skill manifest created** at `skills/[prompt_name]/skill-manifest.json`
✅ **Documentation generated**: `description.md` and `tutorial.md` in `/docs/`
✅ **All template sections present**: Input Parameters, Process, Error Handling, Success Criteria
✅ **Imperative language used** throughout prompt instructions
✅ **Error handling scenarios** comprehensive and specific
✅ **Success criteria defined** with measurable outcomes
✅ **Skill manifest validated** against schema (zero errors)
✅ **Status set correctly**: "experimental" for user-created skills
✅ **Exposure set correctly**: "internal" for user-created skills
✅ **my-prompts competency updated** with new entry point
✅ **Aliases generated** for natural language invocation
✅ **Competency index updated** (if reindexing approved)

## Troubleshooting

**If skill directory already exists:**
```
Alert: Skill directory "skills/[name]/" already exists.
Choose a different name or update the existing skill.
```

**If my-prompts competency not found:**
```
ERROR: my-prompts competency not found.
This should be pre-installed. Your OLAF installation may be corrupted.
```

**If skill name doesn't match pattern:**
```
ERROR: Skill name must be 3-4 words in kebab-case format.
Examples: analyze-code-quality, generate-api-docs, validate-json-schema
```

**If schema validation fails:**
```powershell
# Check schema file exists
Test-Path "core\schemas\olaf-skill-manifest.schema.json"
# Review validation errors shown by system
# System will guide correction
```

**If manifest update fails:**
```powershell
# Check write permissions
Test-Path -Path "core\competencies\my-prompts\competency-manifest.json"
# Verify JSON syntax
Get-Content "core\competencies\my-prompts\competency-manifest.json" | ConvertFrom-Json
```

**If reindexing fails:**
- Verify Python environment is configured
- Check script exists: `core/competencies/prompt-engineer/scripts/select_collection.py`
- Ensure required Python packages installed
- Review error output for specific issues

## Key Learning Points

1. **Complete Skill Package**: The skill creates a full directory structure with manifest, prompt, and documentation - not just a single prompt file
2. **Schema Validation**: All manifests are validated against schemas to ensure compliance and prevent errors
3. **Propose-Confirm-Act Protocol**: Review-before-commit pattern prevents errors and allows refinement
4. **my-prompts Registration**: All user-created skills are centralized in my-prompts competency for easy management
5. **Default Settings**: User skills default to "experimental" status and "internal" exposure - appropriate for new creations
6. **Imperative Language**: Template enforces action-oriented, clear instructions for consistent behavior

## Next Steps to Try

- Test your new skill with real use cases
- Review the generated skill manifest and documentation
- Invoke your skill using any of the generated aliases
- Share skill with team members for feedback
- Consider promoting status from "experimental" to "proven" after validation
- Create related skills for complementary workflows

## Expected Timeline

- **Total creation time:** 20-35 minutes
- **User input required:** ~5 minutes (requirements, name, review, approval)
- **System execution time:** ~10 seconds (generation, validation, file operations)
- **Review and refinement:** 15-25 minutes (thorough review, potential iterations)
- **Reindexing (optional):** ~5 seconds

````