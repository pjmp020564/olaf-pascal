# Share My Prompts - Description

## Purpose
Enable OLAF users to contribute their custom prompts back to the community registry, fostering a collaborative ecosystem of shared knowledge and tools.

## How It Works

### User Journey
1. **Create**: User develops custom prompts in `.olaf/your-data/my-prompts/`
2. **Test**: User validates prompts work in their environment
3. **Share**: User runs this skill to contribute selected prompts
4. **Review**: Expert reviews contribution in `user-prompt-contributions` branch
5. **Distribute**: Approved prompts merge to `distribution` branch
6. **Benefit**: Other users receive prompts via `olaf install`

### Technical Flow
```
.olaf/your-data/my-prompts/        (User's local prompts)
         ↓
  [Share My Prompts Skill]          (Interactive selection)
         ↓
  push_to_contributions.py          (Git automation)
         ↓
  user-prompt-contributions         (Seed repo branch)
         ↓
  [Expert Review]                   (Quality gate)
         ↓
  distribution-integration          (Testing branch)
         ↓
  distribution                      (Production registry)
```

### Shared Tracking
Each skill manifest includes a `metadata.shared` field:
- `false` (or absent): Not yet contributed
- `true`: Already shared with community

This prevents duplicate contributions and shows users their contribution history.

### Branch Strategy
- **user-prompt-contributions**: Dedicated branch for community contributions
- **distribution-integration**: Expert review and testing
- **distribution**: Production-ready prompts

## Prerequisites
- Seed repository configured (`olaf-config.json`)
- GitHub personal access token (write permissions)
- Python 3.12+
- Git CLI installed

## Security Considerations
- Script validates no sensitive data in prompts (API keys, passwords)
- User explicitly selects which prompts to share
- No automatic publishing - requires expert review
- Local manifests preserved if push fails

## Future Enhancements
- Automated validation checks (schema, documentation)
- Contribution guidelines checker
- Community voting/rating system
- Automated PR creation with `gh` CLI
