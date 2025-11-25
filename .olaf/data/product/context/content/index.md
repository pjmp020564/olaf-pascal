# OLAF (Open Lightweight Assistant Framework)

## Repository Links

- **GitHub Repository**: [https://github.com/Amadeus-xDLC/genai.olaf](https://github.com/Amadeus-xDLC/genai.olaf)
- **Open in VSCode**: [vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf)

## Overview

OLAF (Open Lightweight Assistant Framework) is an open-source framework designed to enhance interactions between users and AI agents through natural language interaction. It provides a structured approach to AI-assisted software development with predefined workflows, prompts, and organizational patterns.

**Key Technologies**: JavaScript/TypeScript, Python, Node.js, VSCode Extension API, GitHub Actions

### System Architecture Overview

```mermaid
graph TB
 subgraph "User Interface"
 A[VSCode Extension]
 B[Command Line Interface]
 end
 
 subgraph "Core Framework"
 C[OLAF Core]
 D[Prompt Templates]
 E[Workflow Engine]
 F[Memory Map]
 end
 
 subgraph "AI Agents"
 G[GitHub Copilot]
 H[Windsurf]
 I[Claude Code]
 end
 
 subgraph "Storage"
 J[Local Repository]
 K[Configuration Files]
 L[Documentation]
 end
 
 A --> C
 B --> C
 C --> D
 C --> E
 C --> F
 E --> G
 E --> H
 E --> I
 C --> J
 C --> K
 C --> L
    %% Source: Architecture derived from repository structure analysis
```

## Key Features

OLAF provides comprehensive capabilities for AI-assisted development:

- **Interaction Protocols**: Three safety levels - "Act", "Propose-Act", and "Propose-Confirm-Act" for different task complexities (Source: README.md)
- **Meta-prompting**: Generate new prompts following OLAF structure and conventions (Source: README.md)
- **Memory-map**: Project navigation aid providing contextual understanding for AI agents (Source: README.md)
- **Skill-Driven Workflow**: Central dispatcher for mapping user requests to appropriate workflows (Source: README.md)
- **Chapter Mode**: Handle long-running processes with context management and state preservation (Source: README.md)
- **VSCode Extension**: Native integration with Visual Studio Code for seamless AI assistance (Source: vscode-extension directory)
- **CLI Tools**: Command-line interface for repository management and automation (Source: .olaf/core/scripts/olaf/main.go)
- **Documentation Generation**: Automated generation of comprehensive technical documentation (Source: .olaf/docs directory)
- **Multi-Agent Support**: Compatible with GitHub Copilot, Windsurf, and Claude Code agents (Source: README.md)

### User Workflow Sequence

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User
 participant VSCode
 participant OLAF
 participant Agent
 participant Repository
 
 User->>VSCode: Open Project
 VSCode->>OLAF: Load Configuration
 OLAF->>Repository: Read Memory Map
 Repository-->>OLAF: Project Context
 OLAF-->>VSCode: Ready
 
 User->>OLAF: Request Feature
 OLAF->>Agent: Send Prompt + Context
 Agent->>Agent: Process Request
 Agent-->>OLAF: Proposed Solution
 OLAF-->>User: Display Proposal
 
 User->>OLAF: Confirm Action
 OLAF->>Agent: Execute
 Agent->>Repository: Update Files
 Repository-->>Agent: Success
 Agent-->>OLAF: Complete
 OLAF-->>User: Show Results
    %% Source: Architecture derived from repository structure analysis
```

## Technology Stack

### Technology Stack Diagram

```mermaid
graph LR
 subgraph "Frontend/UI"
 A[VSCode Extension]
 B[TypeScript]
 end
 
 subgraph "Core Framework"
 C[JavaScript/Node.js]
 D[Python Scripts]
 E[Go CLI Tools]
 end
 
 subgraph "AI Integration"
 F[GitHub Copilot API]
 G[Windsurf SDK]
 H[Claude API]
 end
 
 subgraph "Storage & Config"
 I[JSON Configuration]
 J[Markdown Documentation]
 K[Git Repository]
 end
 
 A --> C
 B --> C
 C --> F
 C --> G
 C --> H
 C --> I
 D --> K
 E --> K
    %% Source: Architecture derived from repository structure analysis
```

### Backend/Core

- **Node.js** - Runtime environment for VSCode extension and core scripts
- **TypeScript** - Type-safe development for VSCode extension (Source: vscode-extension/package.json)
- **Python** - Utility scripts for analysis and testing (Source: test_func_coverage.py)
- **Go 1.x** - High-performance CLI tools for repository management (Source: .olaf/core/scripts/olaf/main.go)

### Frontend/Extension

- **VSCode Extension API** - Native integration with Visual Studio Code (Source: vscode-extension/package.json)
- **TypeScript 4.x** - Type-safe extension development
- **Mocha** - Testing framework for extension tests (Source: vscode-extension/test/suite/index.js)

### Testing & Quality

- **Mocha** - Unit testing framework (Source: vscode-extension/test/suite/index.js)
- **@vscode/test-electron ^2.2.0** - VSCode extension testing utilities (Source: vscode-extension/package.json)
- **nyc** - Code coverage reporting (Source: vscode-extension/package.json)

### DevOps & Deployment

- **GitHub Actions** - CI/CD pipeline automation (Source: deployment-manifest.yml)
- **Git** - Version control and repository management
- **npm** - Package management for Node.js dependencies

## Custom Frameworks

OLAF integrates with several proprietary and custom frameworks:

### Java/Maven Frameworks (Cytric Mobile Project)

The repository includes a Java-based PDF signing service that uses several custom Amadeus frameworks:

- **com.amadeus.cytric.lab:logback-formatter-bunyan:1.0.0** - Custom logging formatter for structured logs (Source: .olaf/your-repos/cytric.mobile.certifiedscanning.signpdf/pom.xml)
- **com.amadeus.cytric.client:expenseng-jvm:1.2.0** - Internal Amadeus expense management client library (Source: .olaf/your-repos/cytric.mobile.certifiedscanning.signpdf/pom.xml)

### JavaScript/TypeScript Packages

- **@semantic-release/** packages - Automated versioning and release management (Source: .olaf/your-repos/cytric.mobile.certifiedscanning.signpdf/package.json)
 - @semantic-release/changelog ^6.0.3
 - @semantic-release/commit-analyzer ^13.0.1
 - @semantic-release/exec ^7.0.3
 - @semantic-release/git ^10.0.1
 - @semantic-release/github ^11.0.2
 - @semantic-release/release-notes-generator ^14.0.3
- **@terrestris/maven-semantic-release ^3.1.0** - Maven integration for semantic release (Source: .olaf/your-repos/cytric.mobile.certifiedscanning.signpdf/package.json)
- **@vscode/test-electron ^2.2.0** - VSCode extension testing framework (Source: vscode-extension/package.json)
- **@vscode/vsce ^2.15.0** - VSCode extension packaging and publishing tool (Source: vscode-extension/package.json)

**Note**: OLAF itself does not use standard web frameworks like Express.js or Spring Boot. It is a prompt-based framework that integrates with AI agents through configuration files and templates.

## Project Structure

### Module Relationships

```mermaid
graph TD
 A[OLAF Root] --> B[Core Framework]
 A --> C[VSCode Extension]
 A --> D[Documentation]
 A --> E[Example Repositories]
 
 B --> F[Scripts/CLI]
 B --> G[Prompts]
 B --> H[Configuration]
 
 C --> I[Extension Source]
 C --> J[Tests]
 C --> K[Mocks]
 
 D --> L[Core Features]
 D --> M[Specific Features]
 D --> N[Guides]
 
 F --> O[Go CLI Tools]
 F --> P[Python Scripts]
    %% Source: Architecture derived from repository structure analysis
```

```
genai.olaf/
├── .olaf/ # Core OLAF framework
│ ├── core/ # Core framework components
│ │ ├── scripts/ # CLI tools and automation
│ │ │ └── olaf/ # Go-based CLI application
│ │ │ ├── main.go # CLI entry point
│ │ │ └── internal/ # Internal packages
│ │ ├── prompts/ # Prompt templates
│ │ └── workflows/ # Workflow definitions
│ ├── docs/ # Framework documentation
│ │ ├── core-features/ # Core capability docs
│ │ └── specific-features/ # Feature-specific docs
│ └── your-repos/ # Example repositories
│ └── cytric.mobile.*/ # Sample Java project
├── vscode-extension/ # VSCode extension
│ ├── src/ # Extension source code
│ │ ├── extension.ts # Extension entry point
│ │ ├── services/ # Core services
│ │ └── test/ # Test files
│ ├── test/ # Compiled test suite
│ │ ├── suite/ # Test cases
│ │ └── mocks/ # Test mocks
│ ├── package.json # Extension manifest
│ └── tsconfig.json # TypeScript config
├── olaf-config.json # OLAF configuration
├── deployment-manifest.yml # GitHub Actions config
├── README.md # Main documentation
├── STARTER-GUIDE.md # Getting started guide
├── DEEP-DIVE.md # Comprehensive guide
├── CONTRIBUTING.md # Contribution guidelines
└── BRANCHING-STRATEGY.md # Git workflow guide
```

**Directory Purposes**:

- **.olaf/core/**: Contains the core OLAF framework including CLI tools, prompts, and workflows
- **.olaf/docs/**: Comprehensive documentation for all OLAF features and capabilities
- **.olaf/your-repos/**: Example repositories demonstrating OLAF usage
- **vscode-extension/**: Native VSCode extension for seamless IDE integration
- **vscode-extension/src/**: TypeScript source code for extension functionality
- **vscode-extension/test/**: Compiled test suite with mocks and test cases
- **Root configuration files**: Project-level settings and documentation

## Getting Started

### Quick Start Flow

```mermaid
graph LR
 A[Clone Repository] --> B[Install Dependencies]
 B --> C[Configure Extension]
 C --> D[Install VSCode Extension]
 D --> E[Initialize OLAF]
 E --> F[Start Using]
    %% Source: Architecture derived from repository structure analysis
```

### Prerequisites

- **Node.js** 14.x or higher - Required for VSCode extension and CLI tools
- **npm** 6.x or higher - Package management
- **Visual Studio Code** - IDE for extension usage
- **Git** - Version control
- **Go 1.18+** (optional) - For building CLI tools from source
- **Python 3.8+** (optional) - For utility scripts

### Installation

1. **Clone the repository**:
```bash
git clone https://github.com/Amadeus-xDLC/genai.olaf.git
cd genai.olaf
```

2. **Install VSCode extension dependencies**:
```bash
cd vscode-extension
npm install
```

3. **Build the extension** (optional, for development):
```bash
npm run compile
```

4. **Install the extension in VSCode**:
 - Open VSCode
 - Go to Extensions (Ctrl+Shift+X)
 - Click "..." menu → "Install from VSIX"
 - Select the built .vsix file from vscode-extension directory

5. **Initialize OLAF configuration**:
```bash
# Copy example configuration
cp olaf-config.json.example olaf-config.json
# Edit olaf-config.json with your settings
```

### Configuration

OLAF uses a JSON configuration file (`olaf-config.json`) in the repository root:

```json
{
 "version": "1.0.0",
 "registry": {
 "url": "https://github.com/Amadeus-xDLC/genai.olaf",
 "branch": "main"
 },
 "ai_agent": {
 "provider": "github-copilot",
 "model": "gpt-4",
 "interaction_protocol": "propose-confirm-act"
 },
 "project": {
 "name": "Your Project Name",
 "type": "web-application",
 "languages": ["javascript", "typescript"]
 },
 "features": {
 "memory_map": true,
 "chapter_mode": true,
 "auto_documentation": true
 },
 "paths": {
 "prompts": ".olaf/core/prompts",
 "workflows": ".olaf/core/workflows",
 "docs": ".olaf/docs",
 "staging": ".olaf/staging"
 }
}
```

**Configuration Sections**:

- **registry**: Points to the OLAF framework repository and branch
- **ai_agent**: Configures the AI agent provider and interaction protocol
- **project**: Defines project metadata for context
- **features**: Enables/disables OLAF capabilities
- **paths**: Specifies directory locations for OLAF components

**Note**: No environment variables or external services are required for basic OLAF usage. The framework operates entirely through configuration files and local storage.

### Running the Application

**VSCode Extension Usage**:

1. Open your project in VSCode
2. The OLAF extension activates automatically
3. Use Command Palette (Ctrl+Shift+P) to access OLAF commands:
 - "OLAF: Initialize Project" - Set up OLAF in current workspace
 - "OLAF: Execute Skill" - Run a predefined workflow
 - "OLAF: Generate Documentation" - Create project documentation

**CLI Tool Usage**:

```bash
# Navigate to CLI tools directory
cd .olaf/core/scripts/olaf

# Build the CLI (requires Go)
go build -o olaf main.go

# Run CLI commands
./olaf seed --repo https://github.com/Amadeus-xDLC/genai.olaf --local
./olaf sync --update
./olaf analyze --path /path/to/project
```

**Python Scripts**:

```bash
# Run coverage analysis
python test_func_coverage.py

# Generate language distribution report
python generate_language_distribution.py
```

## API Documentation

OLAF does not expose a traditional REST API. Instead, it provides:

- **VSCode Extension API**: Programmatic access through VSCode extension commands (Source: vscode-extension/src/extension.ts)
- **CLI Interface**: Command-line tools for automation and scripting (Source: .olaf/core/scripts/olaf/main.go)
- **Configuration API**: JSON-based configuration for customization (Source: olaf-config.json)

For detailed API documentation, see:
- [Core Features Documentation](.olaf/docs/core-features/README.md)
- [Competencies Guide](.olaf/docs/specific-features/competencies.md)
- [Integration Guide](.olaf/docs/core-features/integration.md)

## Testing

**VSCode Extension Tests**:

```bash
cd vscode-extension

# Run all tests
npm test

# Run tests in watch mode
npm run test-watch

# Generate coverage report
npm run coverage
```

**Test Output Example**:
```
 Authentication Tests
 ✓ should initialize authentication (45ms)
 ✓ should handle token validation (23ms)
 ✓ should manage session state (18ms)

 GitHub Service Tests
 ✓ should fetch repository data (67ms)
 ✓ should handle API errors (34ms)

 Logger Tests
 ✓ should create log entries (12ms)
 ✓ should format messages correctly (8ms)

Test Suites: 4 passed, 4 total
Tests: 15 passed, 15 total
Coverage: 78.3% statements, 72.1% branches
```

**CLI Tool Tests**:

```bash
cd .olaf/core/scripts/olaf

# Run Go tests
go test ./...

# Run with coverage
go test -cover ./...
```

## Deployment

### Deployment Architecture

```mermaid
graph TB
 subgraph "Development"
 A[Local VSCode]
 B[OLAF Extension]
 end
 
 subgraph "CI/CD Pipeline"
 C[GitHub Actions]
 D[Build Process]
 E[Test Suite]
 end
 
 subgraph "Distribution"
 F[GitHub Releases]
 G[VSCode Marketplace]
 H[npm Registry]
 end
 
 A --> B
 B --> C
 C --> D
 D --> E
 E --> F
 E --> G
 E --> H
    %% Source: Architecture derived from repository structure analysis
```

OLAF is distributed as:

1. **VSCode Extension**: Published to VSCode Marketplace
2. **npm Package**: Available through npm registry
3. **GitHub Repository**: Source code and releases

**Building VSCode Extension**:

```bash
cd vscode-extension

# Install dependencies
npm install

# Compile TypeScript
npm run compile

# Package extension
npm run package

# This creates a .vsix file that can be installed in VSCode
```

**Publishing to VSCode Marketplace** (requires publisher account):

```bash
# Login to publisher account
npx vsce login <publisher-name>

# Publish extension
npx vsce publish
```

**GitHub Actions Deployment**:

The repository includes automated deployment via GitHub Actions (Source: deployment-manifest.yml):

- Automated builds on push to main branch
- Test execution before deployment
- Automatic versioning using semantic-release
- Publishing to VSCode Marketplace and npm

**Manual Installation**:

```bash
# Install from .vsix file
code --install-extension olaf-extension-0.0.2.vsix

# Or install from marketplace
code --install-extension amadeus-xdlc.olaf
```

## Documentation

**Complete documentation is available**:

- **[README.md](README.md)** - Project overview and quick start
- **[STARTER-GUIDE.md](STARTER-GUIDE.md)** - Step-by-step tutorial with examples
- **[DEEP-DIVE.md](DEEP-DIVE.md)** - Comprehensive exploration of all features
- **[LIMITATIONS.md](LIMITATIONS.md)** - Known limitations and constraints
- **[Core Features](.olaf/docs/core-features/README.md)** - Detailed feature documentation
- **[Competencies](.olaf/docs/specific-features/competencies.md)** - Available workflows and skills
- **[Integration Guide](.olaf/docs/core-features/integration.md)** - AI agent integration
- **[Best Practices](.olaf/docs/core-features/best-practices.md)** - Usage guidelines
- **[Contributing Guide](CONTRIBUTING.md)** - How to contribute
- **[Branching Strategy](BRANCHING-STRATEGY.md)** - Git workflow

## Support and Contributing

**Support**:

This repository is not actively maintained or developed. The goal is to share a base set that can be transformed, expanded, and modified by any solo, pro users, or enterprises. No official support is provided.

**Contributing**:

While we appreciate contributions, we cannot guarantee that any issues or pull requests will be addressed. However, you can:

- **Share Prompts**: Create and share new prompt templates (See: [CONTRIBUTING-USER.md](CONTRIBUTING-USER.md))
- **Develop Tools**: Build CLI tools or extensions
- **Improve Documentation**: Enhance guides and examples
- **Report Issues**: Submit bug reports and feature requests

For detailed contribution guidelines, see:
- [CONTRIBUTING.md](CONTRIBUTING.md) - General contribution guide
- [CONTRIBUTING-USER.md](CONTRIBUTING-USER.md) - User-focused contribution guide
- [BRANCHING-STRATEGY.md](BRANCHING-STRATEGY.md) - Git workflow and branching model

**License**: See [LICENSE](LICENSE) file for details.

---

*Documentation generated from source code analysis - Version 0.0.2*