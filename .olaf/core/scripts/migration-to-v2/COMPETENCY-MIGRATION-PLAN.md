# Competency Migration Plan: Feature → Pascal-Recovery

**Date:** November 18, 2025  
**Source Branch:** `feature/olaf-feature-system`  
**Target Branch:** `pascal-recovery`  
**Purpose:** Migrate competencies as restructured skills one by one

---

## Migration Status

### 🔥 HIGH PRIORITY (Do First)

| # | Competency Name | Status | Skill Name | Notes |
|---|----------------|--------|------------|-------|
| 1 | architect | ⏳ Pending | TBD | **PRIORITY** - System design and architecture |
| 2 | librarian | ⏳ Pending | TBD | **PRIORITY** - Knowledge management |
| 3 | product-owner | ⏳ Pending | TBD | **PRIORITY** - Product strategy |
| 4 | researcher | ⏳ Pending | TBD | **PRIORITY** - Research and analysis |
| 5 | technical-writer | ⏳ Pending | TBD | **PRIORITY** - Documentation |

### 📋 MEDIUM PRIORITY

| # | Competency Name | Status | Skill Name | Notes |
|---|----------------|--------|------------|-------|
| 6 | competency-creation | ⏳ Pending | TBD | Meta-competency for creating new competencies |
| 7 | prompt-engineer | ⏳ Pending | TBD | Prompt development |
| 8 | security-officer | ⏳ Pending | TBD | Security analysis |
| 9 | tester | ⏳ Pending | TBD | Testing and QA |
| 10 | vscode-development | ⏳ Pending | TBD | VS Code extension development |

### ⏸️ LOWER PRIORITY

| # | Competency Name | Status | Skill Name | Notes |
|---|----------------|--------|------------|-------|
| 11 | api-test-automation | ⏳ Pending | TBD | API testing |
| 12 | dfd | ⏳ Pending | TBD | Data Flow Diagram |
| 13 | java-migration | ⏳ Pending | TBD | Java migration support |
| 14 | java-migration-engine | ⏳ Pending | TBD | Java migration engine |
| 15 | onboard | ⏳ Pending | TBD | Onboarding support |
| 16 | pdf-analysis | ⏳ Pending | TBD | PDF analysis |
| 17 | process-documentation | ⏳ Pending | TBD | Process documentation |
| 18 | sre | ⏳ Pending | TBD | Site Reliability Engineer |
| 19 | straf | ⏳ Pending | TBD | STRAF framework |

**Status Legend:**
- ⏳ Pending - Not started
- 🔄 In Progress - Being restructured
- ✅ Complete - Migrated and tested
- ⏭️ Skipped - Not needed in pascal-recovery
- ⚠️ Issues - Problems encountered

---

## Existing Competencies (Already in Both Branches)

These need to be compared for differences:

| Competency | In Feature | In Pascal-Recovery | Action Needed |
|-----------|-----------|-------------------|---------------|
| business-analyst | ✓ | ✓ | Compare versions |
| common | ✓ | ✓ | Compare versions |
| developer | ✓ | ✓ | Compare versions |
| git-assistant | ✓ | ✓ | Compare versions |
| olaf-specific-tools | ✓ | ✓ | Compare versions |
| project-manager | ✓ | ✓ | Compare versions |

---

## Pascal-Recovery Only

These exist only in pascal-recovery:

| Competency | Location | Notes |
|-----------|----------|-------|
| my-prompts | `.olaf/core/competencies/my-prompts/` | User-specific prompts |
| olaf-base-skills | `.olaf/core/competencies/olaf-base-skills/` | Base skills framework |

---

## Migration Process

For each competency:

1. **Review** - Examine competency structure in feature branch
   ```bash
   git checkout feature/olaf-feature-system
   ls olaf-core/competencies/<competency-name>
   ```

2. **Analyze** - Understand components:
   - prompts/
   - tools/
   - README.md
   - competency-manifest.json

3. **Restructure** - Convert to skill format following `.olaf/core/competencies/` patterns

4. **Copy** - Move restructured content to pascal-recovery
   ```bash
   git checkout pascal-recovery
   # Copy files
   ```

5. **Test** - Validate skill works correctly

6. **Update Status** - Mark as ✅ Complete in this file

7. **Commit** - Commit with message:
   ```
   feat: migrate <competency-name> as <skill-name> from feature branch
   ```

---

## Commands Quick Reference

### Switch branches
```bash
# View feature competency
git checkout feature/olaf-feature-system

# Work on pascal-recovery
git checkout pascal-recovery
```

### Compare specific competency
```bash
# From feature branch
git show feature/olaf-feature-system:olaf-core/competencies/<name>/README.md

# From pascal-recovery
git show pascal-recovery:.olaf/core/competencies/<name>/README.md
```

### Copy competency (example)
```bash
git checkout feature/olaf-feature-system
git checkout pascal-recovery
# Manually restructure and copy files
```

---

## Notes

- Source: `olaf-core/competencies/` (feature branch)
- Target: `.olaf/core/competencies/` (pascal-recovery)
- Structure differences require manual restructuring per skill
- Update this file after each migration
