
# OLAF Branching Strategy

This document outlines the branching strategy for the OLAF repository to ensure clear development workflows and maintain code quality.

## Branch Overview

### `main` - Minimal Production Branch (Protected)
- **Purpose**: Bare minimum OLAF framework for core functionality
- **Content**: Essential framework components only
- **Status**: Always functional and tested
- **Usage**: Base framework for users who want minimal installation
- **Protection**: Protected - no direct commits, only via pull requests from `main-integration`

### `main-integration` - Main Integration Branch
- **Purpose**: Integration testing for features destined for `main`
- **Status**: Functional but may contain new features under final validation
- **Usage**: Testing ground for core framework features before they reach main
- **Workflow**: Receives pull requests from contributor branches, merges to `main` after validation

### `distribution` - Full Distribution Branch (Protected)
- **Purpose**: Complete OLAF distribution with extended competencies and skills
- **Content**: Full feature set including all competencies, skills, and advanced capabilities
- **Status**: Feature-rich, stable distribution
- **Usage**: Default branch for users wanting complete OLAF experience
- **Protection**: Protected - no direct commits, only via pull requests from `distribution-integration`

### `distribution-integration` - Distribution Integration Branch
- **Purpose**: Integration testing for features destined for `distribution`
- **Status**: May contain new competencies and skills under validation
- **Usage**: Testing ground for extended features and competencies
- **Workflow**: Receives pull requests from contributor branches, merges to `distribution` after validation

## Contribution Workflow

### For Contributors and Prompt Engineers

1. **Create Feature Branch**: Create your own branch from appropriate integration branch
   - For core framework features: branch from `main-integration`
   - For new competencies/skills: branch from `distribution-integration`

2. **Development**: Work on your contributions (prompts, skills, competencies)

3. **Submit Pull Request**: 
   - Target `main-integration` for core framework improvements
   - Target `distribution-integration` for new competencies and skills

4. **Review Process**: Pull requests are reviewed before integration

5. **Integration**: After approval, changes are merged to integration branch

6. **Production Release**: Integration branches are periodically merged to protected branches

### Branch Selection Guide

**Choose `main-integration` for:**
- Core framework bug fixes
- Essential system improvements
- Critical security updates
- Base functionality enhancements

**Choose `distribution-integration` for:**
- New competencies and skills
- Advanced features
- Extended documentation
- Experimental capabilities
- User-contributed prompts

## Branch Protection Rules

- **main**: Protected - requires pull request approval and review
- **distribution**: Protected - requires pull request approval and review  
- **main-integration**: Requires pull request (allows contributor access)
- **distribution-integration**: Requires pull request (allows contributor access)
- **contributor-***: No protection - development freedom

## Best Practices

1. **Always use Pull Requests** - No direct commits to any branch
2. **Clear Branch Naming** - Use descriptive names like `feature-new-competency` or `fix-memory-map`
3. **Target Correct Integration Branch** - Choose based on the scope of your contribution
4. **Test Before PR** - Ensure your contributions work as expected
5. **Document Changes** - Include clear descriptions in pull requests

---

**Last Updated**: November 18, 2025
