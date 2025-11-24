# Share Skills with Team

## Overview

The `share-skills-with-team` skill enables team leads and senior developers to share curated skills, competencies, and knowledge base articles with their team by committing them to the project repository.

## Purpose

In collaborative environments, teams often develop custom OLAF skills and knowledge bases that would benefit all team members. However, by default, OLAF's `.olaf/` directory is typically gitignored to avoid cluttering repositories with framework internals. This skill solves that problem by:

1. **Selective Sharing**: Choose which skills/competencies/KB to share
2. **Git Configuration**: Automatically configure `.gitignore` to track selected items
3. **Team Collaboration**: Enable team-wide access to curated OLAF resources
4. **Version Control**: Track shared resources alongside project code

## Key Features

### Intelligent Discovery
- Scans your OLAF workspace for shareable items
- Identifies custom skills (non-kernel)
- Finds user-created competencies
- Discovers domain-specific knowledge bases

### Git Configuration Management
- Automatically updates `.gitignore` with exceptions
- Configures `.git/info/exclude` if needed
- Uses negative patterns to selectively track items
- Preserves existing ignore rules

### Safe Team Sharing
- Propose-Confirm-Act protocol for safety
- Interactive selection of items
- Descriptive auto-generated commit messages
- Optional automatic push to remote

## Use Cases

### Team Lead Scenario
A team lead develops valuable skills for your tech stack (e.g., BMS expertise, OTF configuration) and wants to share them with the team:

```
User: "share my BMS and OTF skills with the team"
→ Discovers: get-bms-expertise, create-otf-variable
→ Configures .gitignore to track those paths
→ Commits to repository
→ Team pulls and gains instant expertise
```

### Knowledge Base Sharing
Your team has built up domain knowledge that should be shared:

```
User: "share the OTF knowledge base with team"
→ Includes .olaf/data/kb/otf/
→ Updates git configuration
→ Team members get instant access to OTF documentation
```

### Competency Package Distribution
Share entire competency packages with specialized skills:

```
User: "share the amadeus-tooling competency"
→ Shares all skills in competency
→ Team gets complete toolkit
```

## How It Works

### 1. Discovery Phase
Scans `.olaf/` directories for:
- Custom skills in `.olaf/core/skills/`
- User competencies in `.olaf/core/competencies/`
- Knowledge bases in `.olaf/data/kb/`

### 2. Selection Phase
Interactive or automatic selection:
- **Interactive**: Choose specific items
- **All-custom**: Share everything non-kernel

### 3. Git Configuration
Updates version control:
- Adds exceptions to `.gitignore`
- Configures local excludes
- Verifies paths are trackable

### 4. Commit & Push
Git operations:
- Stages selected items
- Creates descriptive commit
- Optionally pushes to remote

### 5. Team Access
Team members can:
- Pull repository changes
- Gain instant access to skills
- Use shared knowledge bases
- Contribute improvements

## Benefits

### For Team Leads
- ✅ Curate and share expertise
- ✅ Standardize team practices
- ✅ Onboard new members faster
- ✅ Version control team knowledge

### For Team Members
- ✅ Access proven skills instantly
- ✅ Learn from team expertise
- ✅ Consistent tooling across team
- ✅ Contribute improvements back

### For Projects
- ✅ Document domain knowledge
- ✅ Preserve institutional knowledge
- ✅ Accelerate development
- ✅ Improve code quality

## Comparison to Other Sharing

### vs. `share-my-prompts`
- **share-my-prompts**: Shares to OLAF **public community** (registry)
- **share-skills-with-team**: Shares to **your team repository** (private)

Different audiences, different purposes:
- Community sharing → Help all OLAF users
- Team sharing → Help your specific team/project

### vs. `git-add-commit`
- **git-add-commit**: Generic git operations
- **share-skills-with-team**: Specialized for OLAF resources with git configuration

## Best Practices

### When to Share
- ✅ Stable, tested skills
- ✅ Domain-specific expertise
- ✅ Reusable patterns
- ✅ Project-specific knowledge

### What to Share
- ✅ Custom skills you created
- ✅ Knowledge bases you built
- ✅ User-created competencies
- ❌ Kernel/framework skills (already in OLAF)
- ❌ Work-in-progress experiments
- ❌ Personal/temporary prompts

### Team Workflow
1. Team lead curates valuable skills
2. Shares to team repository
3. Team members pull changes
4. Team uses shared skills
5. Team contributes improvements
6. Cycle continues

## Technical Details

### Git Ignore Patterns
Typical pattern added to `.gitignore`:

```gitignore
# OLAF framework (ignored by default)
.olaf/

# Shared team skills (tracked)
!.olaf/core/skills/get-bms-expertise/
!.olaf/core/skills/create-otf-variable/
!.olaf/data/kb/bms/
!.olaf/data/kb/otf/
```

### Commit Message Format
Auto-generated messages follow conventional commits:

```
feat: Share team skills and knowledge base

- Add get-bms-expertise: BMS build system expert persona
- Add create-otf-variable: OTF configuration assistant
- Add KB: BMS build system documentation
- Add KB: OTF configuration guide
- Enable team collaboration with curated OLAF resources
```

## Integration

### With Team Onboarding
1. New team member clones repository
2. Runs OLAF installation
3. Shared skills automatically available
4. Instant access to team expertise

### With CI/CD
- Skills and KB tracked in version control
- Changes reviewed in pull requests
- Quality gates for shared resources
- Automated testing of skills

### With Documentation
- Skills become part of project docs
- Knowledge bases complement code
- Living documentation that evolves
- Team practices preserved

## Next Steps After Sharing

### For Team Lead
1. Notify team of new skills (Slack/Teams)
2. Update team OLAF onboarding docs
3. Demonstrate new skills in team meeting
4. Gather feedback for improvements

### For Team Members
1. Pull repository changes: `git pull`
2. Verify skills available: `olaf list skills`
3. Try new skills on tasks
4. Provide feedback to team lead

### For Continuous Improvement
1. Track skill usage and value
2. Iterate based on feedback
3. Share improvements back
4. Build team skill library over time
