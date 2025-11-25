# genai.olaf - Business Analyst Quick Start

**Get productive in 30 minutes**

## What You'll Build
Understand the business value, features, and workflows of the OLAF framework for AI-assisted development.

---

## Your First 30 Minutes

### 1. Setup (5 min)
```bash
cd c:\Users\ppaccaud\coderepos\genai.olaf

# Review business documentation
type README.md
type STARTER-GUIDE.md
```

### 2. Understand the Business Problem (5 min)
**What This System Solves**:
- Accelerates developer onboarding with AI-generated role-specific guides
- Provides structured framework for AI agents to assist with coding tasks
- Standardizes development practices through competency-based prompts
- Automates repository analysis and documentation generation

**Business Value**:
- **Faster Onboarding**: 30-minute guided starts vs days of exploration
- **Consistency**: Standardized development patterns across teams
- **Productivity**: AI agents with domain-specific knowledge
- **Flexibility**: Multi-language, multi-framework support

### 3. Learn Key Features (10 min)

**Core Capabilities**:

1. **Repository Onboarding** (`onboard-me` skill)
   - Analyzes repository structure automatically
   - Detects tech stack and frameworks
   - Generates persona-specific quick start guides
   - Creates architecture and workflow diagrams

2. **AI Agent Framework**
   - **Competencies**: Pre-defined AI agent capabilities
   - **Skills**: Executable Python tools
   - **Context**: Persistent project knowledge

3. **VS Code Integration**
   - Commands accessible via Command Palette
   - Status bar indicators
   - Notification system for task progress

4. **Multi-Persona Support**
   - Architect: System design and decisions
   - Developer: Implementation guides
   - QA Engineer: Testing workflows
   - Business Analyst: Feature understanding
   - Docs Contributor: Documentation improvement

**Business Workflow**:
```mermaid
flowchart TD
    A[New Team Member] --> B[Open Repository in VS Code]
    B --> C[Run: OLAF Onboard Me]
    C --> D{Select Role}
    D -->|Architect| E[System Overview Guide]
    D -->|Developer| F[Code Implementation Guide]
    D -->|QA| G[Testing Guide]
    D -->|Business| H[Feature Guide]
    E --> I[Productive in 30 Minutes]
    F --> I
    G --> I
    H --> I
```

### 4. Explore a Business Workflow (10 min)
**Task**: Understand the onboarding workflow

**Business Process**:
1. **Input**: Repository path
2. **Analysis**: Automatic tech stack detection
3. **Persona Detection**: Identify relevant roles (3-6)
4. **Generation**: Create role-specific quick start guides
5. **Output**: Markdown guides with commands and diagrams
6. **Consumption**: Team members follow 30-minute guides

**Example Scenario**:
```
New Developer Joins Team
↓
Opens Project Repository
↓
Runs "OLAF: Onboard Me" Command
↓
Receives "Backend Developer" Guide
↓
Follows 30-Minute Quick Start:
  - Setup (5 min)
  - Build & Run (5 min)
  - Understand Code (10 min)
  - Make First Change (10 min)
↓
Developer is productive on Day 1
```

---

## Business Features

### Automated Repository Analysis
**Capabilities**:
- Detects programming languages and percentages
- Identifies frameworks (React, Django, Spark, etc.)
- Finds build tools (npm, sbt, Maven, etc.)
- Analyzes architecture patterns
- Discovers entry points and key files

**Business Impact**: Eliminates manual documentation effort

### Role-Based Documentation
**Personas Supported**:
- **Architect**: Focus on design decisions
- **Developer**: Focus on implementation
- **QA Engineer**: Focus on testing
- **Business Analyst**: Focus on features
- **DevOps Engineer**: Focus on deployment
- **Docs Contributor**: Focus on knowledge sharing

**Business Impact**: Each role gets relevant information immediately

### Configuration & Customization
**Customizable Elements**:
- Competency templates (AI agent behaviors)
- Skill scripts (automation tools)
- Context data (project-specific knowledge)
- Persona detection rules

---

## Understanding the Data Model

**Framework Components**:

1. **Competencies** (`.olaf/core/competencies/`)
   - AI agent capability definitions
   - Prompt templates for specific tasks
   - Execution protocols

2. **Skills** (`.olaf/core/skills/`)
   - Python automation tools
   - Repository analysis
   - Documentation generation

3. **Data** (`.olaf/data/`)
   - **Context**: Project-specific information
   - **Practices**: Coding standards
   - **Projects**: Job tracking and changelogs
   - **Product**: Technical and functional specs

4. **Work** (`.olaf/work/`)
   - Temporary execution space
   - Analysis outputs
   - Staging area

**Relationships**:
```mermaid
graph LR
    A[User Request] --> B[Competency]
    B --> C[Skill Execution]
    C --> D[Data Read/Write]
    D --> E[Work Directory]
    E --> F[User Output]
```

---

## Business Workflows

### Onboarding New Team Member
**Steps**:
1. Clone repository
2. Open in VS Code with OLAF extension
3. Run "OLAF: Onboard Me" command
4. Select role (auto-detected or manual)
5. Follow generated 30-minute guide
6. Start contributing on Day 1

### Standardizing Development Practices
**Process**:
1. Define coding standards in `.olaf/data/practices/`
2. Create competency for "code review"
3. AI agent uses standards during reviews
4. Consistent quality across team

### Automating Documentation
**Workflow**:
1. Run repository analysis skill
2. Generate architecture diagrams
3. Create role-specific guides
4. Update documentation automatically
5. Keep docs synchronized with code

---

## Key Performance Indicators

**Productivity Metrics**:
- Time to first commit (target: < 1 day)
- Onboarding duration (target: 30 minutes)
- Documentation freshness (auto-generated)

**Quality Metrics**:
- Code review consistency
- Test coverage maintenance
- Standards compliance

**Adoption Metrics**:
- Number of competencies used
- Skill execution frequency
- Generated guides utilized

---

## Configuration & Business Rules

### Competency Configuration
```bash
# Review available competencies
dir .olaf\core\competencies\
```

**Business Rules**:
- Each competency has execution protocol (Act, Propose-Act, Propose-Confirm-Act)
- Competencies are triggered by user intent patterns
- Context is loaded from `.olaf/data/context/`

### Persona Detection Rules
**Automated Detection**:
- Frontend: TypeScript + React/Vue/Angular
- Backend: Python/Go with API frameworks
- Data Engineer: Python + Spark/pandas
- Architect: ALWAYS included
- Business Analyst: ALWAYS included

---

## Non-Technical System Overview

**How It Works (Simple Terms)**:
```
Developer Request → AI Agent (with competencies) → Automated Tools → Results
```

**Components**:
- **VS Code Extension**: User interface (buttons, commands)
- **Competencies**: AI agent "job descriptions"
- **Skills**: Automation scripts
- **Data**: Project knowledge storage

**User Roles**:
- **Developers**: Use extension for coding assistance
- **Architects**: Review system design outputs
- **Business Analysts**: Understand feature documentation
- **Team Leads**: Configure competencies and practices

---

## Resources

- Getting started: `STARTER-GUIDE.md`
- Installation: `README-INSTALLATION.md`
- Deep dive: `DEEP-DIVE.md`
- Contributing: `CONTRIBUTING.md`

---

**Quick Reference**:
```
Business Value: AI-assisted development with role-specific guidance
Core Process: Analyze → Detect Personas → Generate Guides
Output: 30-minute quick start guides per role
Use Cases: Onboarding, documentation, standards enforcement
```

**Getting Started Checklist**:
- [ ] Understand business problem solved
- [ ] Review onboarding workflow
- [ ] Explore generated guide samples
- [ ] Identify use cases for your team
- [ ] Configure persona detection rules
