# Share Skills with Team

## Overview

The `share-skills-with-team` skill enables a team member to share the entire OLAF framework with their team by committing it to the project repository. This allows instant OLAF setup for all team members without individual installations.

## Purpose

When one team member has OLAF installed locally, they can enable it for the entire team by committing the framework to the repository. This solves the team onboarding problem:

1. **One-Time Setup**: One person enables OLAF for the entire team
2. **Instant Access**: Team members get OLAF via `git pull` - no installation needed
3. **Collaborative**: All team members can modify and improve shared skills
4. **Version Controlled**: OLAF framework tracked alongside project code

## Key Features

### Git Configuration Management
- Automatically updates `.gitignore` to allow OLAF core directories
- Configures `.git/info/exclude` for local git settings
- Uses negative patterns to selectively track 4 core directories
- Keeps personal workspace (`.olaf/work/`) private
- Preserves existing gitignore rules

### Strong Safety Warnings
- Displays prominent warning box before any action
- Requires explicit "yes" confirmation
- Emphasizes that ALL team members can modify OLAF
- Explains git cannot restrict who edits these files
- Uses Propose-Confirm-Act protocol

### Complete Team Sharing
- Shares entire OLAF framework (not selective)
- Commits `.olaf/core/` (framework & all skills)
- Commits `.olaf/data/` (knowledge base & practices)
- Commits `.olaf/docs/` (documentation)
- Commits `.olaf/tools/` (utilities)

## Use Cases

### Team Onboarding
One team member installs OLAF, then shares it with the entire team:

```
User: "share olaf with team"
→ Displays strong warning about team collaboration
→ Configures .gitignore to allow 4 core directories
→ Commits OLAF framework to repository
→ Team runs git pull → instant OLAF access
```

### New Team Member Joins
New developer joins team with OLAF already in repo:

```
New Dev: git clone [repo]
→ OLAF framework already present in .olaf/
→ No installation needed
→ Can immediately use team's skills and knowledge base
```

### Team Collaboration
Team builds domain expertise together:

```
Team Member 1: Creates BMS expertise skill
Team Member 2: git pull → gets new skill
Team Member 2: Improves skill documentation
Team Member 1: git pull → gets improvements
→ Collaborative knowledge building
```

## How It Works

### 1. Warning Display
Shows prominent warning box explaining:
- OLAF framework will be committed to repository
- .gitignore will be modified (affects team)
- All team members can modify OLAF
- Git cannot restrict who edits files
- Lists what will be shared vs. kept private

### 2. Validation Phase
Verifies prerequisites:
- Git repository exists (.git/ directory)
- OLAF directories exist (core, data, docs, tools)

### 3. Git Configuration
Updates version control:
- Adds pattern to `.gitignore`: `.olaf/` then exceptions
- Adds pattern to `.git/info/exclude`: same as gitignore
- Verifies 4 directories are now trackable
- Verifies `.olaf/work/` remains ignored

### 4. Commit & Push
Git operations:
- Stages 4 OLAF directories + .gitignore
- Creates descriptive commit message
- Optionally pushes to remote

## Benefits

### For Team Lead / OLAF Owner
- ✅ Enable OLAF for entire team with one action
- ✅ No need to install OLAF on each machine
- ✅ Version control all team knowledge
- ✅ Standardize team practices

### For Team Members
- ✅ Instant OLAF access via `git pull`
- ✅ No installation needed
- ✅ Can contribute improvements
- ✅ Consistent tooling across team

### For Projects
- ✅ OLAF framework becomes part of project
- ✅ Domain knowledge preserved in repository
- ✅ Faster onboarding for new team members
- ✅ Collaborative skill development

## What Gets Shared

### Committed to Repository (Team Access)
- **`.olaf/core/`** - Framework, all skills, competencies
- **`.olaf/data/`** - Knowledge base, practices, context
- **`.olaf/docs/`** - Documentation
- **`.olaf/tools/`** - Utilities

### Kept Private (Gitignored)
- **`.olaf/work/`** - Personal workspace, stashes, temp files
- **`.olaf/bundles/`** - Generated bundles
- **`.olaf/installs/`** - Installation artifacts
- **`.olaf/orphan-collector/`** - Cleanup temp files
- **`.olaf/your-repos/`** - Personal repo links
- **`.olaf/your-data/`** - Personal data

## Important Warnings

### ⚠️ All Team Members Can Modify OLAF
- Git cannot restrict who edits committed files
- Any team member with push access can modify skills
- Recommend establishing team conventions
- Consider using PR reviews for OLAF changes

### ⚠️ .gitignore Will Be Modified
- This affects the entire team
- Changes are committed to repository
- Preserves existing gitignore rules
- Only adds OLAF-specific patterns

### ⚠️ Large Commit Size
- OLAF framework is comprehensive
- First commit may be substantial
- Subsequent changes are incremental
- Consider repository size limits

## Comparison to Other Approaches

### vs. `share-my-prompts`
- **share-my-prompts**: Shares to OLAF **public community** (registry)
- **share-skills-with-team**: Shares OLAF framework to **your team repository** (private)

Different audiences, different purposes:
- Community sharing → Help all OLAF users worldwide
- Team sharing → Help your specific team/project

### vs. Manual OLAF Installation on Each Machine
- **Manual**: Each team member installs OLAF individually
- **share-skills-with-team**: One person shares via git, everyone gets it

Benefits of team sharing:
- ✅ Faster team onboarding
- ✅ Consistent OLAF version across team
- ✅ Shared customizations and knowledge
- ✅ Collaborative skill development

## Best Practices

### Before Sharing
- ✅ Verify OLAF is working correctly
- ✅ Clean up `.olaf/work/` (personal files stay private)
- ✅ Check repository size limits
- ✅ Inform team about upcoming changes

### Team Governance
- ✅ Establish OLAF ownership (who maintains it)
- ✅ Define modification process (direct commit vs PR)
- ✅ Document team-specific skills and conventions
- ✅ Regular reviews of shared knowledge base

### Team Workflow
1. **OLAF Owner** enables sharing (this skill)
2. **Team Members** pull repository changes
3. **Everyone** can use OLAF immediately
4. **Contributors** can improve skills (push changes)
5. **Team** reviews and merges improvements

## Technical Details

### Git Ignore Pattern
Added to `.gitignore`:

```gitignore
# OLAF Framework - ignore everything by default
.olaf/

# OLAF Framework - share core directories with team
!.olaf/core/
!.olaf/data/
!.olaf/docs/
!.olaf/tools/
```

Also added to `.git/info/exclude` (local configuration).

### Commit Message Format
Auto-generated message:

```
feat: Enable OLAF framework sharing with team

- Share .olaf/core/ (framework & skills)
- Share .olaf/data/ (knowledge base & practices)
- Share .olaf/docs/ (documentation)
- Share .olaf/tools/ (utilities)
- Configure .gitignore for team collaboration
- Keep .olaf/work/ private (personal workspace)

Team members can now pull and use OLAF framework.
All team members can modify OLAF skills and knowledge base.
```

## Integration

### With Team Onboarding
**Traditional Onboarding (Without Team Sharing):**
1. New team member joins
2. Must install OLAF individually
3. Misses team-specific customizations
4. Takes time to set up

**With Team Sharing:**
1. New team member clones repository
2. OLAF already present in `.olaf/`
3. Instant access to team's skills and knowledge
4. Zero setup time for OLAF

### With CI/CD
- OLAF framework tracked in version control
- Changes reviewed in pull requests (optional)
- Team can establish quality gates
- Automated validation possible

### With Documentation
- OLAF becomes part of project documentation
- Skills document team practices
- Knowledge bases complement code
- Living documentation that evolves with project

## Next Steps After Sharing

### For OLAF Owner (Person Who Shared)
1. ✅ Commit completed successfully
2. ✅ Notify team: "OLAF is now in the repo!"
3. ✅ Share instructions: "Run `git pull` to get it"
4. ✅ Document team conventions for OLAF modifications
5. ✅ Consider creating OLAF governance guide

### For Team Members
1. Run: `git pull`
2. Verify OLAF present: `ls .olaf/` (should see core, data, docs, tools)
3. Start using skills: "olaf help me"
4. Contribute improvements: modify skills, commit, push
5. Collaborate with team on skill development

### For Continuous Improvement
1. Track skill usage and value
2. Iterate based on feedback
3. Share improvements back
4. Build team skill library over time
