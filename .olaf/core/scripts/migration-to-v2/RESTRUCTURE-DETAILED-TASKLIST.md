# RESTRUCTURE TO SKILLS - DETAILED TASK LIST

## 📋 OVERVIEW

**Total Remaining**: 55 skills across 6 competency packs  
**Status Updated**: November 15, 2025  
**Priority Order**: Based on current state and dependencies

### � **MIGRATION ACTION TEMPLATE**
**Reference**: See `COMPETENCY-TO-SKILLS-MIGRATION-TEMPLATE.md` for standardized migration pattern
- ✅ **Proven Pattern**: Established with `analyze-function-complexity` migration
- 🔄 **Reusable Process**: Template references fix, complete file copy, cleanup
- 📋 **Quality Checks**: Structure validation, manifest updates, old file removal

### �📊 **CURRENT STATUS SUMMARY**
- ✅ **Common Pack**: COMPLETED (all prompts migrated to skills)
- 🔄 **Prompt-Engineer Pack**: 5 skills done, 8 remaining 
- � **Developer Pack**: 1 skill done, 12 remaining (using standard migration template)
- 📁 **Business-Analyst Pack**: 9 skills ready to start  
- 📁 **Project-Manager Pack**: 15 skills ready to start
- 📁 **Olaf-Specific-Tools Pack**: 6 skills ready to start
- 📁 **Git-Assistant Pack**: 4 skills ready to start

---

## 🚀 **PRIORITY 2: DEVELOPER PACK** (12 remaining skills)

### Status: � IN PROGRESS 
- **Location**: `.olaf/olaf-core/competencies/developer/`
- **Type**: Individual prompt skills (no orchestrators detected)
- **Complexity**: Medium (has docs, templates, tools folders)
- **Progress**: ✅ 1 completed (`analyze-function-complexity`), 12 remaining
- **Manifest**: `competency-manifest-new.json` created and updated

### ✅ **COMPLETED SKILLS:**
1. ✅ `analyze-function-complexity` - **MIGRATED** using standard template pattern

### 📁 **MIGRATION ACTION FOR REMAINING SKILLS:**
**Use**: `COMPETENCY-TO-SKILLS-MIGRATION-TEMPLATE.md` for each skill migration
- Follow proven pattern: create structure, copy files, fix template refs, create manifest, update competency manifest, cleanup
- Critical: Update template references from `[id:competencies_dir]developer/templates/` to `templates/`

### Skills to Migrate:

2. **assess-code-quality-principles** ⚡ → Apply migration template
3. **augment-code-unit-test** ⚡ → Apply migration template  
4. **check-todos-in-code** ⚡ → Apply migration template
5. **deepen-tech-spec-developer** ⚡ → Apply migration template
6. **detect-test-directives** ⚡ → Apply migration template
7. **evolve-code-iteratively** ⚡ → Apply migration template
8. **fix-code-smells** ⚡ → Apply migration template
9. **generate-tech-spec-from-code** ⚡ → Apply migration template
10. **improve-cyclomatic-complexity** ⚡ → Apply migration template
11. **review-code-accessibility** ⚡ → Apply migration template
12. **review-code** ⚡ → Apply migration template
13. **review-github-pr** ⚡ → Apply migration template

## 🚀 **PRIORITY 1: PROMPT-ENGINEER PACK** (8 remaining skills)

### Status: 🔄 IN PROGRESS  
- **Location**: `.olaf/olaf-core/competencies/prompt-engineer/`
- **Type**: Individual prompt skills (no orchestrators detected)
- **Complexity**: Medium (self-referential, interesting dependencies)
- **Progress**: ✅ 5 completed, 8 remaining (conflicts resolved)
- **Manifest**: `competency-manifest-new.json` updated with completed skills

### ✅ **COMPLETED SKILLS:**
1. ✅ `create-skill` - Migrated to new skills architecture
2. ✅ `create-prompt` - Existing skill (need to verify vs create-prompt.md)
3. ✅ `convert-prompt` - Existing skill (need to verify vs convert-prompt-existing.md) 
4. ✅ `share-prompt-to-olaf` - Migrated skill
5. ✅ `import-prompt-unchanged` - **FIXED** - Now in correct location `.olaf/olaf-core/skills/` and added to manifest

### 📁 **SKILLS TO ANALYZE/CREATE:**

1. **check-prompt-compliance** 🔍
   - Source: `prompt-engineer/prompts/check-prompt-compliance.md`
   - Status: NEW - needs migration

2. **condense-olaf-framework** 🔍
   - Source: `prompt-engineer/prompts/condense-olaf-framework.md`  
   - Status: NEW - needs migration

3. **convert-prompt-existing** 🔍 ⚠️
   - Source: `prompt-engineer/prompts/convert-prompt-existing.md`
   - **CONFLICT**: Different from existing `convert-prompt` skill?
   - **Action needed**: Compare and resolve

4. **create-competency-package** 🔍
   - Source: `prompt-engineer/prompts/create-competency-package.md`
   - Status: NEW - needs migration

5. ~~**create-prompt**~~ 🔍 ⚠️
   - Source: `prompt-engineer/prompts/create-prompt.md` 
   - **CONFLICT**: Different from existing `create-prompt` skill?
   - **Action needed**: Compare and resolve

6. **deploy-imported-prompts** 🔍
   - Source: `prompt-engineer/prompts/deploy-imported-prompts.md`
   - Status: NEW - needs migration

7. **generate-step-by-step-tutorial** 🔍  
   - Source: `prompt-engineer/prompts/generate-step-by-step-tutorial.md`
   - Status: NEW - needs migration

8. **generate-workflow** 🔍
   - Source: `prompt-engineer/prompts/generate-workflow.md`
   - Status: NEW - needs migration

9. **import-prompts-to-competency** 🔍 ⚠️
   - Source: `prompt-engineer/prompts/import-prompts-to-competency.md`
   - **Status**: NEEDS MASSIVE REWRITE - original was designed to transform to OLAF skills structure
   - **Conflict**: New `import-prompt-unchanged` skill (different purpose - imports AS-IS)
   - **Action needed**: Rewrite for new skills architecture OR decide if new skill replaces it

10. **select-competency-collection** 🔍
    - Source: `prompt-engineer/prompts/select-competency-collection.md`
    - Status: NEW - needs migration

### Task Checklist:
- [x] ✅ `competency-manifest-new.json` exists
- [x] ✅ 5 skills already completed/migrated  
- [x] ✅ **RESOLVED**: Location issue fixed - `import-prompt-unchanged` in correct location
- [x] ✅ **RESOLVED**: Updated `competency-manifest-new.json` with completed skills
- [ ] ⚠️ **PENDING**: Analyze conflicts (`create-prompt.md` vs `create-prompt` skill, `convert-prompt-existing.md` vs `convert-prompt` skill)
- [ ] Migrate remaining 8 skills (after conflict resolution)
- [ ] Present migration plan for each remaining skill (confirm-propose-act)
- [ ] Update competency-manifest-new.json after each migration
- [ ] Validate final manifest against schema

---

## 🚀 **PRIORITY 2: DEVELOPER PACK** (13 skills)

### Status: 📁 Ready for Migration
- **Location**: `olaf-core/competencies/prompt-engineer/`
- **Type**: Individual prompt skills (no orchestrators detected)
- **Complexity**: Medium (self-referential, interesting dependencies)

### Skills to Create:

1. **check-prompt-compliance** 🔍
   - Source: `prompt-engineer/prompts/check-prompt-compliance.md`
   - Type: Standalone prompt

2. **condense-olaf-framework** 🔍
   - Source: `prompt-engineer/prompts/condense-olaf-framework.md`
   - Type: Standalone prompt

3. **convert-prompt-existing** 🔍
   - Source: `prompt-engineer/prompts/convert-prompt-existing.md`
   - Type: Standalone prompt

4. **create-competency-package** 🔍
   - Source: `prompt-engineer/prompts/create-competency-package.md`
   - Type: Standalone prompt

5. **create-prompt** 🔍
   - Source: `prompt-engineer/prompts/create-prompt.md`
   - Type: Standalone prompt
   - ⚠️ Note: May conflict with existing skill of same name

6. **deploy-imported-prompts** 🔍
   - Source: `prompt-engineer/prompts/deploy-imported-prompts.md`
   - Type: Standalone prompt

7. **generate-step-by-step-tutorial** 🔍
   - Source: `prompt-engineer/prompts/generate-step-by-step-tutorial.md`
   - Type: Standalone prompt

8. **generate-workflow** 🔍
   - Source: `prompt-engineer/prompts/generate-workflow.md`
   - Type: Standalone prompt

9. **import-prompts-to-competency** 🔍
   - Source: `prompt-engineer/prompts/import-prompts-to-competency.md`
   - Type: Standalone prompt

10. **select-competency-collection** 🔍
    - Source: `prompt-engineer/prompts/select-competency-collection.md`
    - Type: Standalone prompt

### Task Checklist:
- [ ] Create `developer/competency-manifest-new.json`
- [ ] Analyze all 13 prompts for dependencies (templates/tools/docs)
- [ ] Present migration plan for each skill (confirm-propose-act)
- [ ] Migrate each skill after approval
- [ ] Update competency-manifest-new.json after each migration
- [ ] Validate final manifest against schema

---

## 🚀 **PRIORITY 3: BUSINESS-ANALYST PACK** (9 skills)

### Status: 📁 Ready for Migration
- **Location**: `.olaf/olaf-core/competencies/business-analyst/`
- **Type**: Individual prompt skills (no orchestrators detected)
- **Complexity**: Medium

### Skills to Create:

1. **analyze-business-requirements** 📊
   - Source: `business-analyst/prompts/analyze-business-requirements.md`
   - Type: Standalone prompt

2. **analyze-spec-vs-code** 📊
   - Source: `business-analyst/prompts/analyze-spec-vs-code.md`
   - Type: Standalone prompt

3. **bootstrap-functional-spec-from-code** 📊
   - Source: `business-analyst/prompts/bootstrap-functional-spec-from-code.md`
   - Type: Standalone prompt

4. **extend-specification** 📊
   - Source: `business-analyst/prompts/extend-specification.md`
   - Type: Standalone prompt

5. **generate-questionnaire** 📊
   - Source: `business-analyst/prompts/generate-questionnaire.md`
   - Type: Standalone prompt

6. **improve-spec** 📊
   - Source: `business-analyst/prompts/improve-spec.md`
   - Type: Standalone prompt

7. **review-prd-spec** 📊
   - Source: `business-analyst/prompts/review-prd-spec.md`
   - Type: Standalone prompt

8. **review-user-story** 📊
   - Source: `business-analyst/prompts/review-user-story.md`
   - Type: Standalone prompt

9. **transform-raw-spec** 📊
   - Source: `business-analyst/prompts/transform-raw-spec.md`
   - Type: Standalone prompt

### 📁 **MIGRATION ACTION FOR BUSINESS-ANALYST PACK:**
**Use**: `COMPETENCY-TO-SKILLS-MIGRATION-TEMPLATE.md` for each skill migration
- Follow proven pattern: create structure, copy files, fix template refs, create manifest, update competency manifest, cleanup
- Critical: Update template references from `[id:competencies_dir]business-analyst/templates/` to `templates/`

### Task Checklist:
- [ ] Create `business-analyst/competency-manifest-new.json` 
- [ ] Apply migration template to all 9 skills systematically
- [ ] Update competency-manifest-new.json after each migration
- [ ] Validate final manifest against schema

---

## 🚀 **PRIORITY 4: PROJECT-MANAGER PACK** (15 skills)

### Status: 📁 Ready for Migration
- **Location**: `olaf-core/competencies/project-manager/`
- **Type**: Individual prompt skills (no orchestrators detected)
- **Complexity**: High (most prompts)

### Skills to Create:

1. **add-product-changelog-entry** 📋
   - Source: `project-manager/prompts/add-product-changelog-entry.md`

2. **analyze-changelog-and-report** 📋
   - Source: `project-manager/prompts/analyze-changelog-and-report.md`

3. **archive-changelog-entries** 📋
   - Source: `project-manager/prompts/archive-changelog-entries.md`

4. **create-changelog-entry** 📋
   - Source: `project-manager/prompts/create-changelog-entry.md`

5. **create-decision-record** 📋
   - Source: `project-manager/prompts/create-decision-record.md`

6. **create-job** 📋
   - Source: `project-manager/prompts/create-job.md`

7. **create-person-record** 📋
   - Source: `project-manager/prompts/create-person-record.md`

8. **generate-commits-from-changelog** 📋
   - Source: `project-manager/prompts/generate-commits-from-changelog.md`

9. **generate-professional-release-notes** 📋
   - Source: `project-manager/prompts/generate-professional-release-notes.md`

10. **generate-tasklist** 📋
    - Source: `project-manager/prompts/generate-tasklist.md`

11. **prepare-conversation-handover** 📋
    - Source: `project-manager/prompts/prepare-conversation-handover.md`

12. **review-progress** 📋
    - Source: `project-manager/prompts/review-progress.md`

13. **run-redocumentation** 📋
    - Source: `project-manager/prompts/run-redocumentation.md`

14. **store-conversation-record** 📋
    - Source: `project-manager/prompts/store-conversation-record.md`

15. **work-on-job** 📋
    - Source: `project-manager/prompts/work-on-job.md`

### 📁 **MIGRATION ACTION FOR PROJECT-MANAGER PACK:**
**Use**: `COMPETENCY-TO-SKILLS-MIGRATION-TEMPLATE.md` for each skill migration
- Follow proven pattern: create structure, copy files, fix template refs, create manifest, update competency manifest, cleanup
- Critical: Update template references from `[id:competencies_dir]project-manager/templates/` to `templates/`

### Task Checklist:
- [ ] Create `project-manager/competency-manifest-new.json`
- [ ] Apply migration template to all 15 skills systematically
- [ ] Update competency-manifest-new.json after each migration
- [ ] Validate final manifest against schema

---

## 🚀 **PRIORITY 5: OLAF-SPECIFIC-TOOLS PACK** (6 skills)

### Status: 📁 Ready for Migration
- **Location**: `olaf-core/competencies/olaf-specific-tools/`
- **Type**: Individual prompt skills + rich dependencies
- **Complexity**: High (has kb/, tools/, templates/, scripts/ folders)

### Skills to Create:

1. **detect-schema-drift** 🔧
   - Source: `olaf-specific-tools/prompts/detect-schema-drift.md`
   - Type: Standalone prompt
   - Dependencies: Likely kb/, tools/ references

2. **generate-validation-report** 🔧
   - Source: `olaf-specific-tools/prompts/generate-validation-report.md`
   - Type: Standalone prompt
   - Dependencies: Likely templates/, tools/ references

3. **merge-competency-pack-to-main** 🔧
   - Source: `olaf-specific-tools/prompts/merge-competency-pack-to-main.md`
   - Type: Standalone prompt
   - Dependencies: Likely tools/, scripts/ references

4. **validate-all-competency-packs** 🔧
   - Source: `olaf-specific-tools/prompts/validate-all-competency-packs.md`
   - Type: Standalone prompt
   - Dependencies: Likely tools/, kb/ references

5. **validate-olaf-artifacts** 🔧
   - Source: `olaf-specific-tools/prompts/validate-olaf-artifacts.md`
   - Type: Standalone prompt
   - Dependencies: Likely tools/, kb/ references

6. **verify-competency-compliance** 🔧
   - Source: `olaf-specific-tools/prompts/verify-competency-compliance.md`
   - Type: Standalone prompt
   - Dependencies: Likely tools/, kb/ references

### 📁 **MIGRATION ACTION FOR OLAF-SPECIFIC-TOOLS PACK:**
**Use**: `COMPETENCY-TO-SKILLS-MIGRATION-TEMPLATE.md` for each skill migration
- **SPECIAL ATTENTION**: High complexity with rich dependencies (kb/, tools/, templates/, scripts/)
- Follow proven pattern BUT ensure all kb/, tools/, scripts/ dependencies are properly copied
- Critical: Update template references from `[id:competencies_dir]olaf-specific-tools/templates/` to `templates/`
- **Extra Step**: May need to copy additional kb/, tools/, scripts/ folders to skill structure

### Task Checklist:
- [ ] Create `olaf-specific-tools/competency-manifest-new.json`
- [ ] ⚠️ Deep dependency analysis required for each skill (kb/, tools/, templates/, scripts/)
- [ ] Apply migration template with enhanced dependency handling
- [ ] Update competency-manifest-new.json after each migration
- [ ] Validate final manifest against schema

---

## 🚀 **PRIORITY 6: GIT-ASSISTANT PACK** (4 skills)

### Status: 📁 Ready for Migration
- **Location**: `olaf-core/competencies/git-assistant/`
- **Type**: Individual prompt skills
- **Complexity**: Medium

### Skills to Create:

1. **create-feature-for-pr** 🐙
   - Source: `git-assistant/prompts/create-feature-for-pr.md`
   - Type: Standalone prompt

2. **git-add-commit** 🐙
   - Source: `git-assistant/prompts/git-add-commit.md`
   - Type: Standalone prompt

3. **merge-branch-with-safety** 🐙
   - Source: `git-assistant/prompts/merge-branch-with-safety.md`
   - Type: Standalone prompt

4. **propose-commit-thread** 🐙
   - Source: `git-assistant/prompts/propose-commit-thread.md`
   - Type: Standalone prompt

### 📁 **MIGRATION ACTION FOR GIT-ASSISTANT PACK:**
**Use**: `COMPETENCY-TO-SKILLS-MIGRATION-TEMPLATE.md` for each skill migration
- Follow proven pattern: create structure, copy files, fix template refs, create manifest, update competency manifest, cleanup
- Critical: Update template references from `[id:competencies_dir]git-assistant/templates/` to `templates/`

### Task Checklist:
- [ ] Create `git-assistant/competency-manifest-new.json`
- [ ] Apply migration template to all 4 skills systematically
- [ ] Update competency-manifest-new.json after each migration
- [ ] Validate final manifest against schema

---

## 🗑️ **EXCLUDED FROM MIGRATION**

### Garbage-Collector Pack
- **Status**: ❌ No prompts to migrate
- **Content**: Only templates folder
- **Action**: Leave as-is (infrastructure pack)

### My-Prompts Pack
- **Status**: ❌ No prompts to migrate
- **Content**: Empty prompts folder, only docs
- **Action**: Leave as-is (user workspace)

---

## 📊 **MIGRATION SUMMARY**

| Pack | Prompts | Priority | Status | Remaining |
|------|---------|----------|--------|-----------|
| ~~common~~ | ~~0~~ | ✅ | COMPLETED | 0 |
| prompt-engineer | 10 | 1 | IN PROGRESS | 8 (5 done: create-skill, import-prompt-unchanged, create-prompt, convert-prompt, share-prompt-to-olaf) |
| developer | 13 | 2 | IN PROGRESS | 12 (1 done: analyze-function-complexity) |
| business-analyst | 9 | 3 | Ready | 9 |
| project-manager | 15 | 4 | Ready | 15 |
| olaf-specific-tools | 6 | 5 | Ready | 6 |
| git-assistant | 4 | 6 | Ready | 4 |
| **TOTAL** | **57** | - | - | **54** |

## 🎯 **RECOMMENDED EXECUTION ORDER WITH MIGRATION TEMPLATE**

1. ✅ ~~**Common Pack**: COMPLETED~~ 
2. 🔄 **Continue with Prompt-Engineer**: 50% done, resolve conflicts and migrate remaining 8 skills
3. 🔄 **Continue with Developer**: 8% done, apply migration template to remaining 12 skills
4. **Follow with Business-Analyst**: Apply migration template systematically
5. **Tackle Project-Manager**: Largest pack, apply migration template with care
6. **Handle Olaf-Specific-Tools**: Most complex dependencies, enhanced migration template
7. **Finish with Git-Assistant**: Apply migration template, easy completion

## ⚠️ **CRITICAL REMINDERS WITH MIGRATION TEMPLATE**

- **ALWAYS use COMPETENCY-TO-SKILLS-MIGRATION-TEMPLATE.md** for systematic migration
- **Template reference fixes**: Change `[id:competencies_dir]{pack}/templates/` to `templates/`
- **Complete file copy**: prompts, templates, docs, tools (where applicable)
- **Manifest creation**: skill-manifest.json with proper BOM for each skill
- **Entry point updates**: Add each skill to competency-manifest-new.json
- **Cleanup critical**: Remove old files from competency packs after migration
- **Quality validation**: Test skills after migration to ensure template refs work
- **Test skills after migration** to ensure no broken references

Would you like me to start with the **developer pack** and begin analyzing the first skill for migration?