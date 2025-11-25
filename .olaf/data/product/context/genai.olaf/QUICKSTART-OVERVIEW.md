# genai.olaf - Onboarding Overview

Welcome to **genai.olaf**! This is the Open Lightweight Assistant Framework - a VS Code extension + AI agent framework for accelerating development.

## Quick Start Guides by Role

We've created role-specific guides to get you productive in 30 minutes:

### 🏛️ Architect
**→ [QUICKSTART-ARCHITECT.md](QUICKSTART-ARCHITECT.md)**

Choose this if you're working on:
- System architecture and design decisions
- Technology stack evaluation (TypeScript, Python, Go)
- Monorepo structure and organization
- Component integration strategy
- **Includes**: Architecture diagrams showing system components

### 📊 Business Analyst
**→ [QUICKSTART-BUSINESS-ANALYST.md](QUICKSTART-BUSINESS-ANALYST.md)**

Choose this if you're working on:
- Understanding business value and features
- Onboarding workflow analysis
- Persona detection and guide generation
- Non-technical system overview
- **Includes**: Business process flowcharts

### 💻 VS Code Extension Developer
**→ [QUICKSTART-VSCODE-EXTENSION-DEVELOPER.md](QUICKSTART-VSCODE-EXTENSION-DEVELOPER.md)**

Choose this if you're working on:
- VS Code extension development
- Command implementation
- Service layer integration
- Extension API usage
- **Includes**: Sequence diagrams for command flow

### 🔧 Backend Developer
**→ [QUICKSTART-BACKEND-DEVELOPER.md](QUICKSTART-BACKEND-DEVELOPER.md)**

Choose this if you're working on:
- Python skills and automation scripts
- Go CLI tools
- Repository analysis tools
- Agent scripting
- **Includes**: Request flow diagrams

### ✅ QA Engineer
**→ [QUICKSTART-QA-ENGINEER.md](QUICKSTART-QA-ENGINEER.md)**

Choose this if you're working on:
- VS Code extension testing (Mocha)
- Python test automation
- Test coverage and quality
- Integration testing

### 📝 Docs Contributor
**→ [QUICKSTART-DOCS-CONTRIBUTOR.md](QUICKSTART-DOCS-CONTRIBUTOR.md)**

Choose this if you're working on:
- Documentation improvements
- Architecture diagrams
- User and developer guides
- API documentation

---

## Project Overview

**Languages**: Python (64.2%), TypeScript (12.0%), Go (7.8%), Java (9.7%), Kotlin (2.9%), JavaScript (2.1%), Shell (1.3%)  
**Frameworks**: VS Code Extension API, Mocha, Webpack  
**Project Type**: VS Code Extension + AI Agent Framework  
**Architecture**: Monorepo with extension, framework core, and sample projects

**Key Directories**:
- `vscode-extension/` - VS Code extension code (TypeScript)
- `.olaf/core/` - Framework core (competencies, skills, schemas)
- `.olaf/data/` - Persistent data (context, practices, projects)
- `.olaf/work/` - Temporary execution space

---

## Not Sure Which Guide to Use?

**Decision Tree**:

1. **Need to understand system architecture and design?**  
   → Start with [Architect guide](QUICKSTART-ARCHITECT.md)

2. **Want to understand business value and workflows?**  
   → Start with [Business Analyst guide](QUICKSTART-BUSINESS-ANALYST.md)

3. **Working on VS Code extension features?**  
   → Start with [VS Code Extension Developer guide](QUICKSTART-VSCODE-EXTENSION-DEVELOPER.md)

4. **Working on Python skills or Go CLI tools?**  
   → Start with [Backend Developer guide](QUICKSTART-BACKEND-DEVELOPER.md)

5. **Writing or running tests?**  
   → Start with [QA Engineer guide](QUICKSTART-QA-ENGINEER.md)

6. **Improving documentation?**  
   → Start with [Docs Contributor guide](QUICKSTART-DOCS-CONTRIBUTOR.md)

7. **Not sure yet?**  
   → Start with [Architect guide](QUICKSTART-ARCHITECT.md) for system overview

---

## Universal Quick Commands

```bash
# Clone and setup
cd c:\Users\ppaccaud\coderepos\genai.olaf

# VS Code Extension
cd vscode-extension
npm install
npm run compile
npm test
# Press F5 to debug

# Python Skills
python .olaf/core/skills/onboard-me/tools/analyze-repository.py --help

# Go CLI
cd .olaf/core/scripts/olaf
go build -o olaf.exe main.go
```

---

## What is OLAF?

**OLAF** = **Open Lightweight Assistant Framework**

A framework that combines:
- **VS Code Extension**: User interface and command palette integration
- **AI Competencies**: Pre-defined agent capabilities and prompts
- **Python Skills**: Automation tools (repository analysis, onboarding, documentation)
- **Structured Data**: Context, practices, and project knowledge

**Core Features**:
- Automated repository onboarding (generates role-specific guides)
- AI agent framework with competency-based prompts
- Multi-language support (Python, TypeScript, Go, Java, Kotlin)
- Monorepo architecture for unified development

---

## Next Steps

1. Pick your role-specific guide above
2. Complete the 30-minute quick start
3. Explore the codebase
4. Check documentation:
   - `README.md` - Project overview
   - `STARTER-GUIDE.md` - Getting started
   - `DEEP-DIVE.md` - Architecture details
   - `CONTRIBUTING.md` - How to contribute

---

**Need help?** Check the troubleshooting sections in your role-specific guide or review `CONTRIBUTING.md`.
