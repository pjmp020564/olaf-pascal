---
name: restructure-competencies-to-skills
description: Transform competency packs into self-sufficient skill modules with proper folder structure
tags: [refactoring, competency-migration, skill-architecture]
---

# Restructure Competency Packs to Self-Sufficient Skills

## Objective

Transform competency packs into self-sufficient skills with proper folder structure containing all necessary resources.

## ⚠️ CRITICAL MIGRATION CHECKLIST

Before starting migration, verify ALL resource types in the competency pack:

- [ ] **Prompts** - Main entry points in `prompts/` directory
- [ ] **Workflows** - Related workflows in `workflows/` or `chatmodes/` directories  
- [ ] **Documentation** - Skill-specific folders in `docs/` directory (e.g., `docs/skill-name/`)
  - Common files: `description.md`, `tutorial.md`
  - Folder name may differ from skill name (e.g., `stash-work` vs `stash-work-session`)
- [ ] **Templates** - Template files in `templates/` directory
- [ ] **Tools** - Scripts/utilities in `tools/` directory
  - Tools are typically **copied** to each skill that uses them
  - Shared tools get copied to multiple skills
- [ ] **Knowledge Base** - Reference materials in `kb/` directory
- [ ] **Helpers** - Helper utilities in `helpers/` directory
- [ ] **Features** - Feature documentation in `features/` directory

**Common oversight**: Missing `docs/<skill-name>/` folders - always check!

## Skill Grouping Logic

**If an orchestrator exists**:
- ONE skill = orchestrator + all its workflows
- All workflows are bundled with the orchestrator they serve

**If NO orchestrator or workflows exist**:
- Each standalone prompt = ONE skill

**Skill Types**:
- **Orchestrator**: Complex prompt that coordinates workflows, tools, and resources
- **Workflow**: Step-by-step process (always part of an orchestrator skill)
- **Prompt**: Simple, standalone prompt with minimal dependencies

## Target Structure

**IMPORTANT**: All skills are created under `.olaf/olaf-core/skills/<skill-name>/` (NOT under competencies/)

Each skill should have this structure:
```
.olaf/olaf-core/skills/
  <skill-name>/           # kebab-case name from orchestrator or prompt filename
    prompts/              # Main orchestrator/prompt + workflows (if any)
    templates/            # Templates referenced by the skill (optional)
    tools/                # Tools/scripts referenced by the skill (optional)
    kb/                   # Knowledge base articles referenced (optional)
    docs/                 # Documentation specific to this skill (optional)
    helpers/              # Helper files/utilities (optional)
    skill-manifest.json   # Skill metadata and dependencies (REQUIRED - must conform to schema)
```

**Note**: If the skill has an orchestrator with workflows, all workflow files go in `prompts/` alongside the main orchestrator.

## Process for Each Competency Pack

### Step 1: Identify Entry Points

**First, check for orchestrators and workflows**:
- Look in `<competency-pack>/prompts/` for orchestrator files
- Check for `workflows/` or `chatmodes/` directories
- Identify relationships: which workflows belong to which orchestrator

**Grouping rules**:
- **Has orchestrator(s)**: Each orchestrator + its workflows = ONE skill
- **No orchestrator**: Each standalone prompt = ONE skill

**Example structures**:
```
Case 1: Orchestrator with workflows
prompts/code-review.md (orchestrator)
workflows/analyze-code.md
workflows/generate-report.md
→ Creates ONE skill: "code-review" containing all three files

Case 2: Standalone prompts
prompts/fix-typo.md
prompts/format-code.md
→ Creates TWO skills: "fix-typo" and "format-code"
```

### Step 1.5: Confirm Plan for Each Skill ⚠️

**CRITICAL**: Before processing ANY skill, you MUST use the **confirm-propose-act** pattern:

1. **Propose** what you intend to do for this specific skill:
   ```
   📋 SKILL MIGRATION PLAN: <skill-name>
   
   Skill Type: [orchestrator|prompt]
   
   Files to move:
   - Prompt: <path>
   - Workflows: <list if any>
   
   Dependencies detected:
   - Skill Dependencies: <list>
   - Templates: <list> ⚠️ CHECK templates/ folder
   - Tools: <list>
   - KB: <list>
   - Helpers: <list>
   - Docs: <list> ⚠️ CHECK docs/ folder for skill-specific subdirectory
   
   Target structure:
   .olaf/olaf-core/skills/<skill-name>/
     prompts/
       - <files>
     templates/
       - <files>
     tools/
       - <files>
     ...
   
   Metadata configuration:
   - Tags: [<source-pack>, <extracted-tags>]
   
   ⚠️ USER INPUT REQUIRED:
   
   Select PROTOCOL (detected: "<extracted-protocol>" from competency-manifest.json):
   1. Act                  - Execute immediately without proposal
   2. Propose-Act          - Propose plan, wait for approval, then act
   3. Propose-Confirm-Act  - Propose, get explicit confirmation at each step, then act
   
   Select STATUS:
   1. proven       - Stable, battle-tested (default for 'common' pack)
   2. experimental - Under development/testing (default for other packs)
   3. mainstream   - Widely adopted
   4. deprecated   - No longer recommended
   
   Select EXPOSURE:
   1. export   - Publicly available (default)
   2. internal - Organization/team only
   3. kernel   - Core framework component
   
   Please respond with: protocol=<number> status=<number> exposure=<number>
   Example: "protocol=2 status=1 exposure=1" or shorthand "2 1 1"
   Or just "approved" to accept defaults shown above.
   ```

2. **Wait for user confirmation** - User will:
   - ✅ Approve with defaults: "approved", "ok", "yes", "proceed"
   - ✅ Approve with selections: "protocol=2 status=1 exposure=1" or shorthand "2 1 1"
   - ❌ Correct: Provide specific corrections
   - ⏸️ Skip: "skip this one"

3. **Act** only after approval

**DO NOT proceed with any file operations without explicit approval for each skill.**

### Step 2: Create Skill Folder Structure

For each skill (orchestrator+workflows OR standalone prompt):

1. **Extract skill name**: 
   - If orchestrator exists: Use orchestrator filename (e.g., `code-review.md` → `code-review`)
   - If standalone prompt: Use prompt filename (e.g., `fix-typo.md` → `fix-typo`)

2. **Create folder structure**:
   ```powershell
   # Example for 'code-review' skill
   mkdir .olaf/olaf-core/skills/<skill-name>
   mkdir .olaf/olaf-core/skills/<skill-name>/prompts
   # Only create subdirectories if dependencies exist:
   mkdir .olaf/olaf-core/skills/<skill-name>/templates  # if templates found
   mkdir .olaf/olaf-core/skills/<skill-name>/tools      # if tools found
   mkdir .olaf/olaf-core/skills/<skill-name>/kb         # if kb found
   mkdir .olaf/olaf-core/skills/<skill-name>/docs       # if docs found
   mkdir .olaf/olaf-core/skills/<skill-name>/helpers    # if helpers found
   ```

3. **Move the prompt(s)**:
   ```powershell
   # For orchestrator skill - move orchestrator AND its workflows
   git mv <competency-pack>/prompts/<orchestrator>.md .olaf/olaf-core/skills/<skill-name>/prompts/
   git mv <competency-pack>/workflows/<workflow-1>.md .olaf/olaf-core/skills/<skill-name>/prompts/
   git mv <competency-pack>/workflows/<workflow-2>.md .olaf/olaf-core/skills/<skill-name>/prompts/
   
   # For standalone prompt skill - move single file
   git mv <competency-pack>/prompts/<prompt>.md .olaf/olaf-core/skills/<skill-name>/prompts/
   ```

4. **Move documentation (if exists)**:
   ```powershell
   # Check for skill-specific docs folder (common pattern: docs/<skill-folder>/)
   # Folder names may differ slightly from skill name (e.g., "stash-work" vs "stash-work-session")
   git mv <competency-pack>/docs/<skill-folder> .olaf/olaf-core/skills/<skill-name>/docs
   ```

5. **Copy tools (if needed)**:
   ```powershell
   # Copy tool files that are used by this skill
   # Example: stash_manager.py is copied to each stash skill that uses it
   Copy-Item <competency-pack>/tools/<tool-file> .olaf/olaf-core/skills/<skill-name>/tools/<tool-file>
   ```

   **IMPORTANT**: Use `git mv` to preserve history. Files should NO LONGER exist in old location after move.

### Step 3: Inspect and Extract References

Read ALL prompt files in the skill (orchestrator + workflows, or single prompt) and identify all references:

**Protocol Detection** (for Step 4 manifest creation):
1. Check prompt frontmatter: `protocol: Act|Propose-Act|Propose-Confirm-Act|Analyze-Report`
2. Check `<competency-pack>/competency-manifest.json` entry_points array for this skill
3. Check olaf-query-competency-index if available
4. **Default to "Propose-Act" if not found or uncertain**

**Templates**: Look for patterns like:
- `[id:competencies_dir]<pack>/templates/<file>`
- `templates/<file>`
- Move referenced templates to `<skill-name>/templates/`

**Tools**: Look for patterns like:
- `[id:competencies_dir]<pack>/tools/<file>`
- `tools/<file>` 
- `python <path>/tools/<file>`
- Move referenced tools to `<skill-name>/tools/`

**Knowledge Base**: Look for patterns like:
- `[id:competencies_dir]<pack>/kb/<file>`
- `kb/<file>`
- Move referenced KB files to `<skill-name>/kb/`

**Skill Dependencies**: Look for patterns like:
- `[id:competencies_dir]common/prompts/<prompt-name>.md` (if it's another skill, not a true helper)
- References to other competencies/skills being invoked
- Document as skill dependency (DO NOT copy the file - it remains in its own skill)

**Helpers**: Look for patterns like:
- Helper utilities that are NOT standalone skills
- Move or link referenced helpers to `<skill-name>/helpers/`

**Documentation**: 
- **CRITICAL**: Check `<competency-pack>/docs/` for skill-specific documentation folders
- Look for folders matching the skill name or prompt name (e.g., `docs/assess-genai-initiative-idea/`, `docs/stash-work/`)
- Common documentation files: `description.md`, `tutorial.md`
- **Move entire documentation folder** to `<skill-name>/docs/` using `git mv`
- Example: `git mv <competency-pack>/docs/<skill-folder> .olaf/olaf-core/skills/<skill-name>/docs`

**Templates**:
- Check `<competency-pack>/templates/` for template files referenced in prompts
- Look for patterns like: `[id:competencies_dir]<pack>/templates/<file>` or `templates/<file>`
- **Copy or move** referenced templates to `<skill-name>/templates/`
- Add to `templates` array in BOM manifest

**Important**: Scan ALL files in the skill (orchestrator + all workflows) to capture all dependencies.

**Critical Distinction - Skill Dependency vs Helper**:
- **Skill Dependency**: Another complete skill that can be invoked independently (e.g., `time-retrieval`)
  - Has its own manifest in `skills/<name>/skill-manifest.json`
  - Add to `skill_dependencies` array in manifest
  - DO NOT copy the file - reference it
- **Helper**: Utility code/prompt used internally, not a standalone skill
  - Does NOT have its own skill manifest
  - Copy to `helpers/` directory
  - Add to `helpers` array in BOM

### Step 4: Create Skill Manifest

Create `<skill-name>/skill-manifest.json` that **STRICTLY CONFORMS** to `olaf-core/schemas/olaf-skill-manifest.schema.json`:

**CRITICAL METADATA STANDARDS**:
- **created**: "2025-05-02" (ISO 8601 date format)
- **updated**: "2025-05-02" (ISO 8601 date format)
- **created_by**: "windsurf"
- **author**: "windsurf ai + p-square"
- **status**: 
  - "proven" (if source pack is `common` = kernel competency)
  - "experimental" (for all other packs)
- **exposure**: "export"
- **protocol**: Extract from these sources (in order):
  1. Prompt frontmatter (look for `protocol:` field)
  2. Current competency-manifest.json entry_points array
  3. Query competency index (olaf-query-competency-index)
  4. **Default to "Propose-Act" if uncertain**
- **aliases**: Extract from these sources (in order):
  1. Current competency-manifest.json entry_points array (deprecated location)
  2. Query competency index (olaf-query-competency-index)
  3. **Leave empty array if uncertain** - aliases are optional
- **maintenance**:
  - **team**: "xdlc prompt-engineers"
  - **primary_maintainer**: "windsurf"
  - **created_by**: "windsurf"

**TAGS**: Must include:
- Original competency pack name (e.g., "common", "developer", "architect")
- Original prompt tags from frontmatter
- Additional relevant tags

```json
{
  "metadata": {
    "id": "<skill-name>",
    "name": "<Human Readable Name>",
    "shortDescription": "<One-line description 10-200 chars>",
    "description": "<Detailed description from prompt>",
    "objectives": [
      "<Objective 1>",
      "<Objective 2>"
    ],
    "tags": ["<source-pack-name>", "<original-tags>", "<additional-tags>"],
    "status": "proven|experimental",
    "exposure": "export",
    "protocol": "Act|Propose-Act|Propose-Confirm-Act|Analyze-Report",
    "aliases": ["<alternative names>", "<trigger phrases>"],
    "version": "1.0.0",
    "author": "windsurf ai + p-square",
    "created": "2025-05-02",
    "updated": "2025-05-02",
    "maintenance": {
      "team": "xdlc prompt-engineers",
      "primary_maintainer": "windsurf",
      "created_by": "windsurf"
    }
  },
  "bom": {
    "prompts": [
      {
        "name": "<prompt-name>",
        "path": "/prompts/<filename>.md",
        "description": "<optional description>"
      }
    ],
    "helpers": [
      {
        "name": "<helper-name>",
        "path": "/helpers/<filename>.md",
        "description": "<optional description>"
      }
    ],
    "templates": [
      {
        "name": "<template-name>",
        "path": "/templates/<filename>.md",
        "type": "markdown|json|yaml|text"
      }
    ],
    "tools": [
      {
        "name": "<tool-name>",
        "path": "/tools/<filename>.py",
        "type": "python|shell|javascript",
        "description": "<optional description>"
      }
    ],
    "kb": [
      {
        "name": "<kb-name>",
        "path": "/kb/<filename>.md",
        "type": "reference|specification|examples|data"
      }
    ],
    "docs": [
      {
        "name": "<doc-name>",
        "path": "/docs/<filename>.md",
        "type": "description|tutorial|reference|guide"
      }
    ],
    "skill_dependencies": [
      {
        "skill_id": "<skill-id>",
        "path": "skills/<skill-name>/prompts/<skill-name>.md",
        "description": "<optional description of how this dependency is used>"
      }
    ]
  }
}
```

**Important Notes**:
- Only include BOM sections that have actual files (omit empty arrays)
- All paths in BOM must start with `/` and be relative to skill root
- `prompts` array in BOM is REQUIRED (minimum 1 item)
- For orchestrator skills, list all workflow files in `prompts` array
- **protocol** field is REQUIRED in metadata - defines interaction protocol for this skill
- **Protocol detection priority**:
  1. Check prompt frontmatter for `protocol:` field
  2. Check current `competency-manifest.json` entry_points for this skill
  3. Check query competency index (olaf-query-competency-index)
  4. **Use "Propose-Act" as default if uncertain or not found**
- Validate against schema: `olaf-core/schemas/olaf-skill-manifest.schema.json`

### Step 5: Update Path References

In ALL moved prompt files (orchestrator and workflows), update all path references:

**Before**:
```markdown
[id:competencies_dir]developer/templates/code-review-template.md
[id:competencies_dir]developer/workflows/analyze-complexity.md
```

**After**:
```markdown
/templates/code-review-template.md
/prompts/analyze-complexity.md
```

**Note**: All paths must be absolute from skill root (start with `/`) to match BOM format in manifest.

### Step 6: Update Competency Manifest

After EACH skill migration, update or create `<competency-pack>/competency-manifest-new.json`:

**CRITICAL**: Must conform to `olaf-core/schemas/olaf-competency-manifest.schema.json`

```json
{
  "metadata": {
    "id": "<competency-pack-name>",
    "name": "<Competency Pack Display Name>",
    "shortDescription": "<One-line description of the pack>",
    "description": "<Detailed description>",
    "objectives": [
      "<Pack objective 1>",
      "<Pack objective 2>"
    ],
    "tags": ["<pack-tags>"],
    "status": "proven|experimental",
    "exposure": "export|internal|kernel",
    "version": "1.0.0",
    "author": "windsurf ai + p-square",
    "created": "2025-05-02",
    "updated": "2025-05-02",
    "maintenance": {
      "team": "xdlc prompt-engineers",
      "primary_maintainer": "windsurf",
      "created_by": "windsurf"
    }
  },
  "bom": {
    "competencies": [
      "<list of skill IDs migrated so far>"
    ],
    "entry_points": [
      {
        "id": "<skill-id>",
        "manifest": "skills/<skill-name>/skill-manifest.json",
        "name": "<Human Readable Skill Name>",
        "description": "<What this skill does>"
      }
    ]
  }
}
```

**IMPORTANT**: Aliases and protocol are now defined in the **skill manifest**, NOT in the competency manifest entry_points. The entry_points only reference the skill via the manifest path.

**Process**:
1. After migrating each skill, add its entry to `entry_points` array
2. Add skill ID to `competencies` array
3. Update `updated` timestamp to current date
4. Save as `competency-manifest-new.json` in pack directory
5. Keep incrementally updating this file after each skill migration

**Note**: Do NOT delete `competency-manifest.json` (old version) - keep both files during migration.

### Step 7: Handle Shared Resources

For resources used by multiple skills:

**Option 1: Duplicate** - If file is small and rarely changes
**Option 2: Keep in pack root** - For truly shared resources (common helpers)
**Option 3: Create a common skill** - For frequently shared utilities

Document shared dependencies in manifest.

**IMPORTANT**: When moving files, they should NO LONGER exist in their original location. Use `git mv` to preserve history but ensure files are removed from source.

## Execution Order

1. Start with one competency pack (e.g., `common`)
2. **For each skill**:
   a. Analyze and identify all components
   b. **Present migration plan to user (confirm-propose-act)**
   c. **Wait for approval**
   d. Execute migration only after approval
   e. **Update competency-manifest-new.json** with the migrated skill
   f. Verify migration success (file no longer in old location)
3. After all skills in pack are migrated:
   - Finalize `competency-manifest-new.json`
   - Validate against schema
   - Keep old folders (don't delete) but ensure all files are moved

**⚠️ NEVER skip the confirmation step - always get user approval before moving/modifying files**

## Verification Checklist

For each migrated skill (verify AFTER user approval):

- [ ] **Confirmation received** - User approved the migration plan
- [ ] Skill folder created with all subfolders
- [ ] Main prompt moved to `prompts/`
- [ ] All workflows moved to `prompts/` (if orchestrator skill)
- [ ] All referenced templates moved to `templates/`
- [ ] All referenced tools moved to `tools/`
- [ ] All referenced KB articles moved to `kb/`
- [ ] Relevant docs moved to `docs/`
- [ ] Helpers moved or linked in `helpers/`
- [ ] `skill-manifest.json` created with complete metadata
- [ ] Path references in prompt updated to absolute paths from skill root
- [ ] Path references in workflows updated (if applicable)
- [ ] **Files NO LONGER exist in old location** (git mv completed)
- [ ] **competency-manifest-new.json updated** with new skill entry
- [ ] Skill can be invoked independently
- [ ] No broken references in any files
- [ ] Both manifests validate against their respective schemas

## Example: Migrate 'review-code' Skill

### Phase 1: Analysis and Proposal

```
📋 SKILL MIGRATION PLAN: review-code

Skill Type: orchestrator

Files to move:
- Orchestrator: developer/prompts/review-code.md
- Workflows: 
  - developer/workflows/analyze-complexity.md
  - developer/workflows/security-scan.md

Dependencies detected:
- Templates: 
  - developer/templates/code-review-template.md
  - developer/templates/code-review-action-plan-template.md
- Tools: 
  - developer/tools/complexity-analyzer.py
- KB: (none found)
- Helpers: 
  - common/prompts/time-retrieval.md
- Docs:
  - developer/docs/code-review-guidelines.md

Target structure:
.olaf/olaf-core/skills/review-code/
  prompts/
    - review-code.md
    - analyze-complexity.md
    - security-scan.md
  templates/
    - code-review-template.md
    - code-review-action-plan-template.md
  tools/
    - complexity-analyzer.py
  docs/
    - code-review-guidelines.md
  skill-manifest.json

Manifest metadata:
  - status: "experimental" (from developer pack, not common)
  - protocol: "Propose-Act" (from competency-manifest.json or default)
  - tags: ["developer", "code-review", "quality", "security"]
  - created: "2025-05-02"
  - author: "windsurf ai + p-square"

Awaiting approval before proceeding...
```

**USER: "approved"** ← Wait for this

### Phase 2: Execution (only after approval)

```powershell
# 1. Create structure
$skill = "review-code"
New-Item -ItemType Directory -Path ".olaf/olaf-core/skills/$skill/prompts" -Force
New-Item -ItemType Directory -Path ".olaf/olaf-core/skills/$skill/templates" -Force
New-Item -ItemType Directory -Path ".olaf/olaf-core/skills/$skill/tools" -Force
New-Item -ItemType Directory -Path ".olaf/olaf-core/skills/$skill/docs" -Force

# 2. Move orchestrator and workflows
git mv "olaf-core/competencies/developer/prompts/$skill.md" ".olaf/olaf-core/skills/$skill/prompts/"
git mv "olaf-core/competencies/developer/workflows/analyze-complexity.md" ".olaf/olaf-core/skills/$skill/prompts/"
git mv "olaf-core/competencies/developer/workflows/security-scan.md" ".olaf/olaf-core/skills/$skill/prompts/"

# 3. Move dependencies
git mv "olaf-core/competencies/developer/templates/code-review-template.md" ".olaf/olaf-core/skills/$skill/templates/"
git mv "olaf-core/competencies/developer/templates/code-review-action-plan-template.md" ".olaf/olaf-core/skills/$skill/templates/"
git mv "olaf-core/competencies/developer/tools/complexity-analyzer.py" ".olaf/olaf-core/skills/$skill/tools/"
git mv "olaf-core/competencies/developer/docs/code-review-guidelines.md" ".olaf/olaf-core/skills/$skill/docs/"

# 4. Create skill-manifest.json (schema-compliant)
# (See Step 4 for full template)

# 5. Update path references in all prompt files
# Change [id:competencies_dir]developer/... to /templates/... or /prompts/...

# 6. Update competency-manifest-new.json in developer pack
# Add entry for review-code skill to entry_points array
```

### Phase 3: Update Competency Manifest

```json
// developer/competency-manifest-new.json
{
  "metadata": {
    "id": "developer",
    "name": "Developer Competency Package",
    "shortDescription": "Development-focused skills and workflows",
    "objectives": [
      "Provide code review and quality analysis capabilities",
      "Support development best practices and workflows"
    ],
    "tags": ["developer", "code-quality", "workflows"],
    "status": "experimental",
  "metadata": {
    "id": "developer",
    "name": "Developer Competency Package",
    "version": "2.0.0",
    "status": "proven",
    "exposure": "export",
    "version": "1.0.0",
    "author": "windsurf ai + p-square",
    "created": "2025-05-02",
    "updated": "2025-05-02",
    "maintenance": {
      "team": "xdlc prompt-engineers",
      "primary_maintainer": "windsurf",
      "created_by": "windsurf"
    }
  },
  "bom": {
    "competencies": ["review-code"],
    "entry_points": [
      {
        "id": "review-code",
        "manifest": "skills/review-code/skill-manifest.json",
        "name": "Code Review",
        "description": "Comprehensive code review with complexity analysis and security scanning"
      }
    ]
  }
}
```

**Note**: In this new architecture, **both aliases and protocol** are defined in the **skill manifest** (`skills/review-code/skill-manifest.json`), not in the competency manifest entry_points.

Example skill manifest for review-code would include:
```json
{
  "metadata": {
    "id": "review-code",
    "protocol": "Propose-Act",
    "aliases": ["code review", "review my code", "analyze code"],
    ...
  }
}
```

## Post-Migration

After all skills are migrated:

1. Verify all files moved (prompts/, templates/, tools/, kb/ folders should be empty in competency pack)
2. **DO NOT delete empty folders** - leave directory structure intact
3. Finalize `competency-manifest-new.json` with all migrated skills
4. Validate `competency-manifest-new.json` against schema: `olaf-core/schemas/olaf-competency-manifest.schema.json`
5. Validate all skill manifests against schema: `olaf-core/schemas/olaf-skill-manifest.schema.json`
6. Test all skills to ensure no broken references
7. Update any documentation referencing old competency paths to new skill paths
8. Create a `MIGRATION-COMPLETE.md` in the pack documenting:
   - Number of skills migrated
   - List of all skills created
   - Any shared resources kept in pack root
   - Migration date and validation results

## Notes

- **⚠️ ALWAYS use confirm-propose-act**: Present plan, wait for approval, then execute
- **Location**: ALL skills go under `.olaf/olaf-core/skills/<skill-name>/` (NOT in competencies/)
- **File movement**: Use `git mv` - files should NO LONGER exist in old location after move
- **Folder preservation**: DO NOT delete empty folders in competency packs
- **Manifest updates**: Update `competency-manifest-new.json` AFTER EACH skill migration
- **Schema compliance**: 
  - Skills: `olaf-core/schemas/olaf-skill-manifest.schema.json`
  - Competencies: `olaf-core/schemas/olaf-competency-manifest.schema.json`
- **Metadata standards**: Use exact values for created, updated, author, status, exposure, maintenance
- **Tags**: Include source competency pack name + original tags
- **Status**: "proven" for `common` pack, "experimental" for others
- **Preserve git history**: Use `git mv` instead of `mv` when possible
- **Start small**: Begin with one or two simple skills to validate approach
- **Skill grouping**: Orchestrator + its workflows = ONE skill; standalone prompts = individual skills
- **Check alternative locations**: Some packs may have `workflows/` or `chatmodes/` folders
- **Scan all files**: When extracting dependencies, check orchestrator AND all workflow files
- **Document dependencies**: Be thorough in documenting cross-skill dependencies
- **Test incrementally**: Don't migrate everything at once
- **Keep backups**: Work on a branch, commit frequently
- **User corrections**: If user corrects the plan, update and re-propose before executing

## Common Patterns to Look For

When inspecting prompts, these patterns indicate dependencies:

```markdown
# Templates
[id:competencies_dir]<pack>/templates/<file>
templates/<file>
Use template: `<path>`

# Tools  
python [id:competencies_dir]<pack>/tools/<file>
Run: `<path>/tools/<file>`
Located: `<path>/tools/<file>`

# KB
[id:competencies_dir]<pack>/kb/<file>
kb/<file>
See knowledge base: `<path>`

# Helpers
[id:competencies_dir]common/prompts/<file>
helpers/<file>

# Docs
See documentation: `<path>`
Refer to docs/<file>
```

---

**Priority Packs to Migrate**:
1. `common` - Kernel competencies, most referenced, clear helper structure
2. `developer` - Most prompts, clear structure
3. `architect` - Well-defined skills
4. `business-analyst` - Moderate complexity
5. `prompt-engineer` - Self-referential, interesting case
6. `amadeus-cpp-tools` - Has KB folder already

**Start with**: `common` pack - Contains kernel utilities and helpers used across all other competencies

