# Share Skills with Team - Tutorial

This tutorial walks you through sharing custom OLAF skills and knowledge bases with your team repository.

## Prerequisites

- Git repository initialized in your project
- OLAF framework installed
- Custom skills or knowledge bases created
- Write access to team repository

## Tutorial Scenarios

### Scenario 1: Share Single Skill

**Situation**: You've created a valuable `create-otf-variable` skill and want to share it with your team.

**Steps**:

1. **Invoke the skill**:
   ```
   olaf share skills with team
   ```

2. **Review discovered items**:
   ```
   Found the following items to potentially share:
   
   Skills (3 found):
     1. create-otf-variable - Guide OTF variable creation
     2. get-bms-expertise - Load BMS expert persona
     3. my-custom-helper - My personal helper
   ```

3. **Select items to share**:
   ```
   Which items would you like to share? 1
   ```

4. **Review proposed changes**:
   ```
   Will configure .gitignore to track:
     • .olaf/core/skills/create-otf-variable/
   
   Commit message:
   feat: Share create-otf-variable skill with team
   
   - Add create-otf-variable: Guide OTF variable creation
   - Enable team to create OTF configuration variables
   
   Proceed? (yes/no)
   ```

5. **Confirm**:
   ```
   yes
   ```

6. **Result**:
   ```
   ✓ Updated .gitignore with 1 exception
   ✓ Staged .olaf/core/skills/create-otf-variable/
   ✓ Committed: feat: Share create-otf-variable skill with team
   
   Team members can now pull and use this skill!
   ```

### Scenario 2: Share Skills with Knowledge Base

**Situation**: You've built both BMS skills and comprehensive KB documentation.

**Steps**:

1. **Invoke with KB included**:
   ```
   olaf share skills with team include_kb=true
   ```

2. **Review all discovered items**:
   ```
   Found the following items to potentially share:
   
   Skills (2 found):
     1. get-bms-expertise - BMS build system expert
     2. create-otf-variable - OTF variable creator
   
   Knowledge Base (3 found):
     3. kb/bms - BMS build system documentation
     4. kb/otf - OTF configuration guide
     5. kb/amadeus-patterns - Amadeus coding patterns
   ```

3. **Select multiple items**:
   ```
   Which items would you like to share? 1,2,3,4
   ```

4. **Review comprehensive changes**:
   ```
   Will configure .gitignore to track:
     • .olaf/core/skills/get-bms-expertise/
     • .olaf/core/skills/create-otf-variable/
     • .olaf/data/kb/bms/
     • .olaf/data/kb/otf/
   
   Commit message:
   feat: Share Amadeus tooling skills and knowledge base
   
   - Add get-bms-expertise: BMS build system expert persona
   - Add create-otf-variable: OTF configuration assistant
   - Add KB: BMS build system documentation
   - Add KB: OTF configuration guide
   - Enable team collaboration with Amadeus tooling expertise
   
   Proceed? (yes/no)
   ```

5. **Confirm and push**:
   ```
   yes, and push to origin
   ```

6. **Result**:
   ```
   ✓ Updated .gitignore with 4 exceptions
   ✓ Staged 2 skills and 2 KB directories
   ✓ Committed: feat: Share Amadeus tooling skills and knowledge base
   ✓ Pushed to origin/feature-pascal-clean-onboarding
   
   Successfully shared with team:
   
   Skills:
     • .olaf/core/skills/get-bms-expertise/
     • .olaf/core/skills/create-otf-variable/
   
   Knowledge Base:
     • .olaf/data/kb/bms/
     • .olaf/data/kb/otf/
   
   Team members can now pull these resources!
   ```

### Scenario 3: Share All Custom Resources

**Situation**: You want to share everything you've created, not kernel skills.

**Steps**:

1. **Invoke with all-custom mode**:
   ```
   olaf share skills with team selection_mode=all-custom
   ```

2. **Review automatic selection**:
   ```
   Automatically selected all custom resources:
   
   Skills (4 found):
     ✓ get-bms-expertise
     ✓ create-otf-variable
     ✓ my-domain-helper
     ✓ team-workflow-pattern
   
   Knowledge Base (2 found):
     ✓ kb/bms
     ✓ kb/domain-specifics
   
   Total: 4 skills, 2 KB directories
   
   Proceed? (yes/no)
   ```

3. **Confirm**:
   ```
   yes
   ```

4. **Result**: All custom items shared with team

### Scenario 4: Custom Commit Message

**Situation**: You want a specific commit message for context.

**Steps**:

1. **Invoke with custom message**:
   ```
   olaf share skills with team commit_message="feat(amadeus): Add Amadeus C++ tooling expertise for team

   This includes BMS build system and OTF configuration skills
   developed during the migration project. These will accelerate
   team onboarding and ensure consistent practices.
   
   Closes #123"
   ```

2. **Select items**: (interactive selection)

3. **Review your custom message**:
   ```
   Commit message:
   feat(amadeus): Add Amadeus C++ tooling expertise for team
   
   This includes BMS build system and OTF configuration skills
   developed during the migration project. These will accelerate
   team onboarding and ensure consistent practices.
   
   Closes #123
   
   Proceed? (yes/no)
   ```

4. **Result**: Committed with your message

## Understanding Git Configuration

### Before Sharing

Typical `.gitignore`:
```gitignore
# Ignore OLAF framework
.olaf/
```

Result: **Nothing in `.olaf/` is tracked**

### After Sharing

Updated `.gitignore`:
```gitignore
# Ignore OLAF framework
.olaf/

# Shared team skills (tracked)
!.olaf/core/skills/get-bms-expertise/
!.olaf/core/skills/create-otf-variable/
!.olaf/data/kb/bms/
!.olaf/data/kb/otf/
```

Result: **Only shared items are tracked**

### Verification

Check what's tracked:
```powershell
git status
```

Should show:
```
Changes to be committed:
  new file:   .olaf/core/skills/create-otf-variable/skill-manifest.json
  new file:   .olaf/core/skills/create-otf-variable/prompts/create-otf-variable.md
  new file:   .olaf/data/kb/otf/otf-configuration-guide.md
  ...
```

## Team Member Workflow

### Receiving Shared Skills

**Team member steps**:

1. **Pull repository**:
   ```powershell
   git pull origin main
   ```

2. **Verify skills available**:
   ```
   olaf list skills
   ```
   
   Should show:
   ```
   Available skills:
   ...
   - create-otf-variable
   - get-bms-expertise
   ...
   ```

3. **Use shared skills**:
   ```
   olaf get-bms-expertise
   olaf create otf variable
   ```

4. **Access knowledge base**:
   Knowledge bases are automatically available when referenced by skills

### Contributing Improvements

Team members can improve shared skills:

1. **Modify skill**:
   Edit files in `.olaf/core/skills/[skill-name]/`

2. **Test improvements**:
   Use the skill to verify changes

3. **Commit and push**:
   ```powershell
   git add .olaf/core/skills/[skill-name]/
   git commit -m "improve: Enhance [skill-name] with XYZ"
   git push
   ```

4. **Team benefits**:
   Other team members pull and get improvements

## Common Patterns

### Pattern 1: Weekly Skill Sharing
Team lead curates weekly:
```
Monday: Create/improve skills
Friday: olaf share skills with team
Team: Pulls on Monday, uses all week
```

### Pattern 2: Project Milestone Sharing
Share skills at project milestones:
```
Sprint end: Share skills developed during sprint
Team retrospective: Review and improve shared skills
Next sprint: Team uses improved skills
```

### Pattern 3: Onboarding Package
Create comprehensive onboarding:
```
olaf share skills with team selection_mode=all-custom
New team member: Clones repo, instant access to expertise
```

## Troubleshooting

### Issue: Skills Not Showing After Pull

**Problem**: Team member pulled but doesn't see skills

**Solution**:
1. Verify files were pulled: `ls .olaf/core/skills/`
2. Check OLAF can see them: `olaf list skills`
3. If not visible, check skill manifests are valid

### Issue: Git Ignore Not Working

**Problem**: Files still ignored after sharing

**Solution**:
1. Check `.gitignore` has exceptions (negative patterns with `!`)
2. Verify pattern order (exceptions must come after ignore rule)
3. Test with: `git check-ignore -v .olaf/core/skills/my-skill/skill-manifest.json`
4. If still ignored, add more specific exception

### Issue: Too Many Files Shared

**Problem**: Shared more than intended

**Solution**:
1. Review what was committed: `git show HEAD`
2. If not pushed yet, amend: `git reset HEAD~1`
3. Re-run with specific selection
4. Be more selective in interactive mode

## Best Practices Checklist

Before sharing:
- ✅ Test skills thoroughly
- ✅ Document skills with description.md
- ✅ Remove sensitive/personal data
- ✅ Verify KB articles are complete
- ✅ Check commit message is descriptive

After sharing:
- ✅ Notify team (Slack/Teams/Email)
- ✅ Update team documentation
- ✅ Demonstrate skills in team meeting
- ✅ Gather feedback
- ✅ Iterate based on usage

## Next Steps

After completing this tutorial:

1. **Identify skills to share**: Review your custom skills and KB
2. **Share with team**: Use `olaf share skills with team`
3. **Notify team**: Let them know what's available
4. **Gather feedback**: Improve based on team input
5. **Build skill library**: Continue sharing valuable resources

## Related Skills

- `create-skill` - Create new skills to share
- `git-add-commit` - Generic git operations
- `share-my-prompts` - Share to OLAF community (different from team sharing)
- `list-skills` - View all available skills
