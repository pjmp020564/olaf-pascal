# genai.olaf - Architect Quick Start

**Get productive in 30 minutes**

## What You'll Build
Understand the OLAF framework architecture and evaluate design decisions for this monorepo VS Code extension + AI agent system.

---

## Your First 30 Minutes

### 1. Setup (5 min)
```bash
cd c:\Users\ppaccaud\coderepos\genai.olaf

# Review architecture documentation
# Explore directory structure
dir .olaf\core
dir vscode-extension
```

### 2. Map the System (5 min)
**High-Level Architecture**:
```mermaid
graph TB
    subgraph "VS Code Extension"
        EXT[Extension Host]
        CMD[Commands]
        SVC[Services]
    end
    
    subgraph "OLAF Framework"
        COMP[Competencies]
        SKILL[Skills/Python]
        CLI[Go CLI Tools]
    end
    
    subgraph "Data & Config"
        DATA[.olaf/data]
        WORK[.olaf/work]
        CFG[olaf-config.json]
    end
    
    USER[User] --> EXT
    EXT --> CMD
    CMD --> SVC
    SVC --> COMP
    SVC --> SKILL
    SKILL --> DATA
    SKILL --> WORK
    CLI --> DATA
    CFG -.-> EXT
    CFG -.-> SKILL
```

**Verify**: Navigate through key directories to confirm structure.

### 3. Understand the Architecture (10 min)

**Technology Stack & Rationale**:
- **TypeScript (12%)**: VS Code extension with type safety
- **Python (64.2%)**: AI agent scripts and skills (flexibility, rapid development)
- **Go (7.8%)**: CLI tools (performance, single binary distribution)
- **Java/Kotlin**: Sample projects and test repositories
- **Mocha/Webpack**: Extension testing and bundling

**Key Architectural Decisions**:

1. **Monorepo Design**: 
   - **Why**: Single source of truth for framework + extension + sample projects
   - **Trade-off**: Complex structure vs easier cross-component changes

2. **Multi-Language Strategy**:
   - **TypeScript**: Extension UI layer (VS Code API requirement)
   - **Python**: Agent logic (LLM integration, rapid prototyping)
   - **Go**: System tools (performance, deployment simplicity)

3. **Framework Structure**:
   ```
   .olaf/core/          → Framework brain (competencies, skills)
   .olaf/data/          → Working data (context, projects, practices)
   .olaf/work/          → Temporary execution space
   vscode-extension/    → User interface layer
   ```

4. **Separation of Concerns**:
   - **Extension**: VS Code integration, UI, commands
   - **Skills**: Reusable Python tools (repository analysis, onboarding)
   - **Competencies**: LLM prompt templates for agent behaviors
   - **Data**: Persistent context and configuration

**Component Boundaries**:
- `vscode-extension/` - VS Code API integration
- `.olaf/core/skills/` - Standalone Python tools
- `.olaf/core/competencies/` - Agent prompt templates
- `.olaf/data/` - Structured data storage

### 4. Analyze a Design Decision (10 min)
**Task**: Evaluate the monorepo vs multi-repo approach

**Questions to Consider**:
1. Why keep extension and framework in one repo?
2. How does this affect versioning and releases?
3. What are the CI/CD implications?
4. How does it impact developer onboarding?

**Trade-offs**:
- ✅ **Atomic changes** across extension and framework
- ✅ **Shared samples** and test repositories
- ❌ **Large repo** size (451 files)
- ❌ **Complex** build process

---

## Common Architecture Tasks

### Analyze Component Dependencies
```bash
# TypeScript dependencies
cd vscode-extension
npm list --depth=0

# Python imports
grep -r "^import\|^from" .olaf/core/skills/

# Go module dependencies
cd .olaf/core/scripts/olaf
go mod graph
```

### Review Data Flow
**Extension Command → Skill Execution**:
1. User executes command in VS Code
2. Extension command handler invoked
3. Service layer processes request
4. Python skill script executed (subprocess)
5. Results written to `.olaf/work/`
6. Extension reads results and updates UI

### Evaluate Scalability
**Current State**:
- Monorepo supports 451 files across 7 languages
- Extension loads competencies dynamically
- Skills are stateless Python scripts

**Considerations**:
- Extension activation time with many competencies
- File system I/O for large repositories
- Memory usage for context loading

---

## Architectural Concerns

### Scalability Patterns
**Current State**:
- **Extension**: Lazy loading of competencies
- **Skills**: Stateless, parallelizable Python scripts
- **Data**: File-based storage (JSON, Markdown)

**Considerations**:
- Large repository analysis performance
- Context file size growth
- Multiple concurrent skill executions

### Performance Trade-offs
**Design Choices**:
- **File-based storage**: Simple, transparent vs database performance
- **Python skills**: Flexibility vs startup overhead
- **Monorepo**: Development speed vs build complexity

### Maintainability
**Strengths**:
- Clear separation: Extension ↔ Framework ↔ Data
- TypeScript type safety in extension
- Modular skill architecture
- Comprehensive documentation

**Areas to Monitor**:
- Competency template growth and organization
- Data directory structure evolution
- Cross-language integration complexity

---

## Evolution Strategy

### Adding New Capabilities
1. **New Command**: Add to `vscode-extension/package.json` + `src/commands/`
2. **New Skill**: Create Python script in `.olaf/core/skills/`
3. **New Competency**: Add prompt template in `.olaf/core/competencies/`

### Scaling Considerations
- **Horizontal**: Multiple skill executions in parallel
- **Vertical**: Optimize Python script performance
- **Storage**: Consider database for large context data

### Technology Upgrades
- VS Code API version migration
- Python version upgrade (currently 3.12+)
- Go version upgrade (currently 1.21+)
- TypeScript/Node.js updates

---

## Integration Architecture

**Data Flow**:
```mermaid
flowchart LR
    A[User Input] --> B[VS Code Extension]
    B --> C{Command Type}
    C -->|Skill| D[Python Skill]
    C -->|Config| E[Read/Write Data]
    D --> F[.olaf/work/]
    E --> G[.olaf/data/]
    F --> H[Extension UI Update]
    G --> H
```

**External Dependencies**:
- VS Code Extension API
- Node.js runtime (Extension)
- Python 3.12+ runtime (Skills)
- Go 1.21+ compiler (CLI tools)

---

## Design Patterns

**1. Command Pattern**: VS Code commands → Service layer
**2. Strategy Pattern**: Different skill implementations
**3. Template Pattern**: Competency prompt templates
**4. Repository Pattern**: Data storage in `.olaf/data/`

---

## Resources

- Architecture docs: `DEEP-DIVE.md`
- Contributing guide: `CONTRIBUTING.md`
- Workspace structure: `workspace-analysis.md`
- VS Code Extension API: https://code.visualstudio.com/api

---

**Quick Reference**:
```bash
# Explore structure
dir .olaf\core              # Framework core
dir vscode-extension        # Extension code
dir .olaf\data              # Persistent data

# Analyze dependencies
npm list --depth=0          # Extension deps
go mod graph                # Go CLI deps
```

**Key Metrics to Track**:
- Extension activation time
- Skill execution duration
- Data directory size growth
- Number of competencies loaded
