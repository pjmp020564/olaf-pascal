# Contributing to OLAF

Welcome to the OLAF (Open Lightweight Assistant Framework) project! We're thrilled that you're interested in contributing. This guide will help you find the right way to contribute based on your interests and expertise.

---

## 🎯 Ways to Contribute

OLAF welcomes contributions from everyone, whether you're a user, developer, or documentation enthusiast. Choose the contribution path that fits you best:

### 👤 For Users: Share Your Prompts and Skills

**Best for:** Anyone using OLAF who wants to create and share prompts, skills, or competencies

If you want to:
- Create custom prompts for your workflows
- Share your prompts with the community
- Contribute skills that help other teams
- Improve existing prompts

**➡️ See [CONTRIBUTING-USER.md](CONTRIBUTING-USER.md)** - Complete guide to creating and sharing prompts

---

### 🛠️ For Developers: Build OLAF Tools

**Best for:** Developers who want to improve the OLAF infrastructure

#### CLI Tool Development

Contributing to the `olaf.exe` command-line tool:
- Add new commands
- Fix bugs in existing commands
- Improve build processes
- Add platform support

**➡️ See [.olaf/core/scripts/olaf/CONTRIBUTING.md](.olaf/core/scripts/olaf/CONTRIBUTING.md)** - CLI tool development guide

#### VSCode Extension Development

Contributing to the OLAF VSCode/Windsurf extension:
- Add new extension features
- Improve installation workflows
- Fix extension bugs
- Enhance IDE integration

**➡️ See [vscode-extension/README.md](vscode-extension/README.md)** - Extension development guide

---

### 📚 For Writers: Improve Documentation

**Best for:** Technical writers and documentation enthusiasts

If you want to:
- Improve existing documentation
- Add tutorials and guides
- Fix typos or clarify instructions
- Translate documentation

**How to contribute:**
1. Fork the repository
2. Make your documentation changes
3. Submit a Pull Request with clear description of improvements

**Documentation locations:**
- Main docs: `.olaf/docs/`
- Getting started: `.olaf/docs/getting-started/`
- Features: `.olaf/docs/core-features/`
- Installation: `README-INSTALLATION.md`

---

### 🌐 Advanced Contributions

**Best for:** Experienced users and architects extending OLAF

There are many ways to contribute to the broader OLAF ecosystem:

#### Best Practices & Runtime Injection
- Create best practice guidelines that can be injected at runtime
- Improve the intent-based context injector (see `.github/instructions/`)
- Add domain-specific practices to `.olaf/olaf-data/practices/`

**➡️ See [.olaf/docs/core-features/best-practices.md](.olaf/docs/core-features/best-practices.md)**

#### Testing & Curation
- Test and validate existing skills
- Curate user-contributed prompts and skills
- Review and improve competency definitions
- Ensure cross-platform compatibility

**➡️ See [.olaf/docs/specific-features/competencies.md](.olaf/docs/specific-features/competencies.md)**

#### OLAF Registries
- Set up organization-specific OLAF registries
- Create domain-focused skill collections
- Configure private registries for enterprise use
- Manage distribution and versioning

**➡️ See [.olaf/docs/core-features/organization.md](.olaf/docs/core-features/organization.md)**

#### Enterprise Skills
- Develop enterprise-specific skills and competencies
- Integrate with proprietary tools and workflows
- Create industry-specific prompt collections
- Build custom integration patterns

**➡️ See [.olaf/docs/core-features/integration.md](.olaf/docs/core-features/integration.md)**

#### General Documentation & Testing
- Review documentation for accuracy
- Test installation procedures on different platforms
- Report defects or missing documentation
- Improve user experience through better guides

**➡️ See [DEEP-DIVE.md](DEEP-DIVE.md)** for complete documentation index

---

### 🐛 Report Issues

**Best for:** Anyone who finds bugs or has suggestions

Found a bug or have a feature request?

1. **Check existing issues**: [GitHub Issues](https://github.com/Amadeus-xDLC/genai.olaf/issues)
2. **Create a new issue** if it doesn't exist:
   - For prompts/skills: Describe the issue and expected behavior
   - For CLI tool: Include version (`olaf --version`), platform, and error messages
   - For extension: Include VSCode/Windsurf version and extension version

**Issue Templates:**
- Bug Report
- Feature Request
- Prompt/Skill Improvement
- Documentation Issue

---

## 🚀 Quick Start Guide

### First Time Contributing?

**Step 1: Choose Your Path**
- Creating prompts? → [CONTRIBUTING-USER.md](CONTRIBUTING-USER.md)
- Coding CLI tool? → [.olaf/core/scripts/olaf/CONTRIBUTING.md](.olaf/core/scripts/olaf/CONTRIBUTING.md)
- Writing docs? → See [Documentation](#-for-writers-improve-documentation) above
- Advanced topics? → See [Advanced Contributions](#-advanced-contributions) above

**Step 2: Set Up Your Environment**
- Fork the repository
- Clone your fork locally
- Follow setup instructions in your chosen guide

**Step 3: Make Your Contribution**
- Follow the guidelines in your specific contribution guide
- Test your changes thoroughly
- Document what you've done

**Step 4: Submit Your Work**
- Create a Pull Request
- Provide clear description
- Respond to review feedback

---

## 📋 Contribution Guidelines

### All Contributors Must:

✅ **Follow the Code of Conduct**
- Be respectful and inclusive
- Welcome newcomers
- Accept constructive criticism
- Focus on what's best for the community

✅ **Write Clear Descriptions**
- Explain what your contribution does
- Provide examples when applicable
- List any dependencies or requirements

✅ **Follow Git Workflow**
- Read the [Branching Strategy](BRANCHING-STRATEGY.md) for detailed workflow
- Use pull requests - no direct commits to protected branches
- Target the correct integration branch based on your contribution type
- Use descriptive branch names

✅ **Test Your Changes**
- User contributions: Test prompts with real scenarios
- Code contributions: Test on multiple platforms when possible
- Documentation: Check for broken links and formatting

✅ **Be Patient**
- Review process takes time
- Reviewers are volunteers
- Feedback helps improve quality

### Commit Message Format

Use conventional commit format:

```
feat(scope): add new feature
fix(scope): fix bug in component
docs(scope): update documentation
style(scope): formatting changes
refactor(scope): code restructuring
test(scope): add or update tests
chore(scope): maintenance tasks
```

**Examples:**
```
feat(cli): add olaf distribute command
fix(prompts): correct template path in create-prompt
docs(readme): update installation instructions
feat(user): add generate-pseudocode prompt
```

---

## 🎓 Learning Resources

### Understanding OLAF

- **Main README**: [README.md](README.md) - Project overview
- **Installation**: [README-INSTALLATION.md](README-INSTALLATION.md) - How to install OLAF
- **Getting Started**: [STARTER-GUIDE.md](STARTER-GUIDE.md)
- **Features**: [.olaf/docs/features.md](.olaf/docs/features.md)

### For Prompt Creators

- **Prompt Engineering**: [.olaf/docs/core-features/prompt-engineering.md](.olaf/docs/core-features/prompt-engineering.md)
- **Example Conversations**: [.olaf/docs/starter-guide-examples/conversations/](.olaf/docs/starter-guide-examples/conversations/)
- **User Guide**: [CONTRIBUTING-USER.md](CONTRIBUTING-USER.md)

### For Developers

- **CLI Tool Source**: [.olaf/core/scripts/olaf/](.olaf/core/scripts/olaf/)
- **Extension Source**: [vscode-extension/](vscode-extension/)
- **CLI Documentation**: [.olaf/core/scripts/olaf/README.md](.olaf/core/scripts/olaf/README.md)

---

## 🔄 Review Process

### What to Expect

1. **Submission**: You create a Pull Request
2. **Initial Review**: 3-5 business days for first look
3. **Feedback**: Reviewers may request changes
4. **Iteration**: You update based on feedback
5. **Approval**: Once approved, changes are merged
6. **Release**: Your contribution appears in next release

### Timeline Estimates

- **User prompts**: 2-4 weeks (includes testing and refinement)
- **Bug fixes**: 1-2 weeks
- **New features**: 2-6 weeks (depending on complexity)
- **Documentation**: 1-2 weeks

### Review Criteria

**All contributions are reviewed for:**
- ✅ Quality and correctness
- ✅ Adherence to guidelines
- ✅ Value to the community
- ✅ Compatibility and testing
- ✅ Documentation completeness

---

## 🏆 Recognition

We value all contributions! Contributors are recognized through:

- 🌟 **Contributors List**: Added to project contributors
- 📝 **Release Notes**: Credited in release announcements
- 🎖️ **GitHub Profile**: Contributions show on your GitHub profile
- 💬 **Community Recognition**: Shoutouts in discussions and updates

---

## 📞 Getting Help

### Have Questions?

- **General Questions**: [GitHub Discussions](https://github.com/Amadeus-xDLC/genai.olaf/discussions)
- **Bug Reports**: [GitHub Issues](https://github.com/Amadeus-xDLC/genai.olaf/issues)
- **Prompt Creation Help**: Check [CONTRIBUTING-USER.md](CONTRIBUTING-USER.md)
- **Technical Issues**: Check [.olaf/core/scripts/olaf/CONTRIBUTING.md](.olaf/core/scripts/olaf/CONTRIBUTING.md)

### Community

- **Discussions**: Share ideas, ask questions, get help
- **Issues**: Report bugs, request features
- **Pull Requests**: Submit your contributions

---

## 📜 License

By contributing to OLAF, you agree that your contributions will be licensed under the same license as the project. See [LICENSE](LICENSE) for details.

---

## 🙏 Thank You!

Every contribution, big or small, helps make OLAF better for everyone. Whether you're:
- 👤 Sharing a helpful prompt
- 🛠️ Fixing a bug
- 📚 Improving documentation
- 🐛 Reporting an issue

**You're making a difference!**

We appreciate your time, effort, and dedication to improving OLAF.

---

*Ready to contribute? Choose your path above and let's build something amazing together!* 🚀
