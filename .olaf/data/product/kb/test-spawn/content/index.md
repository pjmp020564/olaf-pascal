# OLAF CLI Tool

## Repository Links

- **GitHub Repository**: [https://github.com/Amadeus-xDLC/genai.olaf](https://github.com/Amadeus-xDLC/genai.olaf)
- **Open in VSCode**: [vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf)

## Overview

OLAF (Orchestrated Language-Aware Framework) is a command-line tool written in Go for managing OLAF installations across Git repositories. It enables discovery, installation, bundling, and distribution of OLAF competencies and skills, providing a framework for orchestrating language-aware development workflows. The tool supports both interactive and non-interactive modes, with capabilities for multi-repository operations, bundle creation, and registry management.

**Key Technologies**: Go 1.21, GitHub API, Git

### System Architecture Overview

```mermaid
graph TB
 subgraph "CLI Interface"
 CLI[OLAF CLI]
 end
 
 subgraph "Core Commands"
 INSTALL[Install Command]
 LS[List Command]
 BUNDLE[Bundle Command]
 SEED[Seed Command]
 DIST[Distribute Command]
 end
 
 subgraph "Internal Modules"
 CONFIG[Config Manager]
 GITHUB[GitHub Client]
 SYNCER[Content Syncer]
 COLLECT[Collections]
 UI[UI Components]
 end
 
 subgraph "External Resources"
 REPO[GitHub Repositories]
 LOCAL[Local File System]
 end
 
 CLI --> INSTALL
 CLI --> LS
 CLI --> BUNDLE
 CLI --> SEED
 CLI --> DIST
 
 INSTALL --> CONFIG
 INSTALL --> GITHUB
 INSTALL --> SYNCER
 INSTALL --> COLLECT
 INSTALL --> UI
 
 BUNDLE --> LOCAL
 SEED --> CONFIG
 DIST --> GITHUB
 
 GITHUB --> REPO
 SYNCER --> LOCAL
 CONFIG --> LOCAL
    %% Source: Architecture derived from repository structure analysis
```

## Key Features

### Installation Management
- **Framework Installation**: Install OLAF competencies and skills into single or multiple repositories with support for custom registry sources (Source: main.go)
- **Interactive Selection**: User-friendly interactive mode with multi-select UI for choosing collections to install (Source: internal/ui/select.go)
- **Non-Interactive Mode**: Automated installation with pre-selected collection IDs for CI/CD pipelines (Source: main.go)
- **Multi-Repository Support**: Detect and install across multiple Git repositories in a directory tree (Source: main.go)
- **Dry-Run Mode**: Preview installation changes without modifying local files (Source: main.go)

### Content Management
- **Skill Listing**: List all available skills in the current repository with optional verbose output (Source: main.go)
- **Bundle Creation**: Generate distribution bundles (ZIP and TAR.GZ) from local OLAF content with manifest validation (Source: main.go)
- **Content Synchronization**: Sync competencies and skills from GitHub repositories with conflict detection (Source: internal/syncer/syncer.go)
- **Collection Resolution**: Resolve dependencies between collections and handle transitive dependencies (Source: internal/collections/resolve.go)

### Registry Configuration
- **Registry Seeding**: Configure registry repository and branch at local or global scope (Source: main.go)
- **Configuration Management**: Support for local (repository-level) and global (~/.olaf-global) configuration files (Source: internal/config/config.go)
- **GitHub Integration**: Direct integration with GitHub API for content retrieval and repository operations (Source: internal/githubx/githubx.go)

### Distribution
- **Multi-Repository Distribution**: Automatically distribute OLAF across multiple repositories with progress tracking (Source: main.go)
- **Parallel Processing**: Concurrent installation across multiple repositories with configurable worker pools (Source: main.go)
- **Error Handling**: Comprehensive error reporting with detailed failure information per repository (Source: main.go)

## Technology Stack

### Technology Stack Diagram

```mermaid
graph LR
 subgraph "CLI Layer"
 GO[Go 1.21]
 FLAGS[Flag Package]
 end
 
 subgraph "Core Libraries"
 HTTP[HTTP Client]
 JSON[JSON Parser]
 FS[File System]
 ARCHIVE[Archive/Zip/Tar]
 end
 
 subgraph "External APIs"
 GITHUB_API[GitHub API]
 GIT[Git CLI]
 end
 
 subgraph "Internal Packages"
 CONFIG_PKG[Config Package]
 SYNCER_PKG[Syncer Package]
 GITHUB_PKG[GitHub Package]
 COLLECT_PKG[Collections Package]
 UI_PKG[UI Package]
 MODEL_PKG[Model Package]
 UTIL_PKG[Util Package]
 end
 
 GO --> FLAGS
 GO --> HTTP
 GO --> JSON
 GO --> FS
 GO --> ARCHIVE
 
 HTTP --> GITHUB_API
 FS --> GIT
 
 GO --> CONFIG_PKG
 GO --> SYNCER_PKG
 GO --> GITHUB_PKG
 GO --> COLLECT_PKG
 GO --> UI_PKG
 GO --> MODEL_PKG
 GO --> UTIL_PKG
    %% Source: Architecture derived from repository structure analysis
    %% Components verified from: API endpoints
```

### Backend
- **Go 1.21** - Primary programming language for CLI tool (Source: go.mod)
- **Standard Library** - Extensive use of Go standard library packages:
 - `flag` - Command-line flag parsing
 - `net/http` - HTTP client for GitHub API
 - `encoding/json` - JSON parsing and serialization
 - `archive/zip` and `archive/tar` - Bundle creation
 - `compress/gzip` - Compression support
 - `crypto/sha256` - Checksum generation
 - `path/filepath` - Cross-platform file path handling

### External Integration
- **GitHub API** - Direct API integration for repository content retrieval (Source: internal/githubx/githubx.go)
- **Git CLI** - Command-line Git operations for repository management (Source: main.go)

### Internal Packages
- **collections** - Collection management and dependency resolution (Source: internal/collections/)
- **config** - Configuration file handling and registry management (Source: internal/config/)
- **githubx** - GitHub API client wrapper (Source: internal/githubx/)
- **model** - Data models for OLAF structures (Source: internal/model/)
- **syncer** - Content synchronization engine (Source: internal/syncer/)
- **ui** - Interactive UI components (Source: internal/ui/)
- **util** - Utility functions and helpers (Source: internal/util/)

### Testing & Quality
- **Go Testing** - Built-in Go testing framework (Source: main_test.go, internal/syncer/syncer_test.go)
- **Coverage Reporting** - Code coverage analysis with coverage.out files (Source: coverage.out)

### Build & Distribution
- **PowerShell Build Script** - Windows binary compilation (Source: build-binaries.ps1)
- **Bash Build Script** - Unix/Linux binary compilation (Source: build-binaries.sh)
- **Cross-Platform Support** - Builds for Windows, macOS, and Linux (Source: build-binaries.sh)

## Project Structure

### Module Relationships

```mermaid
graph TD
 MAIN[main.go] --> CONFIG[config package]
 MAIN --> SYNCER[syncer package]
 MAIN --> GITHUB[githubx package]
 MAIN --> COLLECT[collections package]
 MAIN --> UI[ui package]
 MAIN --> UTIL[util package]
 MAIN --> MODEL[model package]
 
 SYNCER --> GITHUB
 SYNCER --> CONFIG
 SYNCER --> MODEL
 
 COLLECT --> MODEL
 COLLECT --> CONFIG
 
 CONFIG --> MODEL
 
 GITHUB --> MODEL
    %% Source: Architecture derived from repository structure analysis
```

```
olaf/
├── main.go # CLI entry point and command handlers
├── main_test.go # Main package tests
├── go.mod # Go module dependencies
├── build-binaries.ps1 # Windows build script
├── build-binaries.sh # Unix/Linux build script
├── bundle.manifest.json # Bundle manifest configuration
├── coverage.out # Test coverage report
├── olaf.exe # Compiled Windows binary
├── README.md # User documentation
├── CONTRIBUTING.md # Contribution guidelines
└── internal/ # Internal packages
 ├── collections/ # Collection management
 │ ├── collections.go # Collection operations
 │ └── resolve.go # Dependency resolution
 ├── config/ # Configuration management
 │ ├── config.go # Config file handling
 │ └── seed.go # Registry seeding
 ├── githubx/ # GitHub API client
 │ ├── githubx.go # API client implementation
 │ └── contents.go # Content retrieval
 ├── model/ # Data models
 │ └── model.go # OLAF data structures
 ├── syncer/ # Content synchronization
 │ ├── syncer.go # Sync engine
 │ ├── syncer_test.go # Sync tests
 │ └── coverage.out # Syncer coverage
 ├── ui/ # User interface
 │ └── select.go # Interactive selection UI
 └── util/ # Utilities
 └── util.go # Helper functions
```

**Directory Purposes**:
- **main.go**: CLI entry point implementing all commands (install, ls, bundle, seed, distribute) with flag parsing and command routing
- **internal/collections/**: Manages OLAF collections, resolves dependencies, and handles collection metadata
- **internal/config/**: Handles olaf-config.json files at local and global scopes, manages registry configuration
- **internal/githubx/**: Wraps GitHub API for repository content retrieval, handles authentication and rate limiting
- **internal/model/**: Defines data structures for collections, competencies, skills, and configuration
- **internal/syncer/**: Synchronizes content from remote repositories to local file system, handles conflicts
- **internal/ui/**: Provides interactive terminal UI for collection selection
- **internal/util/**: Common utility functions for file operations, Git operations, and URL parsing

## Getting Started

### Quick Start Flow

```mermaid
graph LR
 A[Install Go 1.21+] --> B[Clone Repository]
 B --> C[Build Binary]
 C --> D[Configure GitHub Token]
 D --> E[Run OLAF Commands]
 E --> F[Install Collections]
    %% Source: Architecture derived from repository structure analysis
```

### Prerequisites

- **Go** 1.21 or higher - Required for building from source (Source: go.mod)
- **Git** - Required for repository operations and multi-repo detection (Source: main.go)
- **GitHub Token** - Optional but recommended for API rate limit increases (Source: main.go)
 - Set via `GITHUB_TOKEN` or `GH_TOKEN` environment variable
 - Or pass via `--token` flag

### Installation

1. **Clone the repository**:
```bash
git clone https://github.com/Amadeus-xDLC/genai.olaf.git
cd genai.olaf/.olaf/core/scripts/olaf
```

2. **Build the binary**:

**On Windows**:
```powershell
.\build-binaries.ps1
```

**On Unix/Linux/macOS**:
```bash
chmod +x build-binaries.sh
./build-binaries.sh
```

The build scripts create platform-specific binaries in the `bin/` directory.

3. **Add to PATH** (optional):
```bash
# Linux/macOS
export PATH=$PATH:/path/to/olaf/bin

# Windows (PowerShell)
$env:PATH += ";C:\path\to\olaf\bin"
```

4. **Verify installation**:
```bash
olaf --version
```

### Configuration

#### GitHub Token Setup

For increased API rate limits and private repository access, configure a GitHub personal access token:

**Environment Variable** (recommended):
```bash
# Linux/macOS
export GITHUB_TOKEN=ghp_your_token_here

# Windows (PowerShell)
$env:GITHUB_TOKEN="ghp_your_token_here"
```

**Command-Line Flag**:
```bash
olaf install --token ghp_your_token_here
```

#### Registry Configuration

Configure the OLAF registry repository using the `seed` command:

**Interactive Mode**:
```bash
olaf seed --local
# Prompts for registry URL: https://github.com/Amadeus-xDLC/genai.olaf@main
```

**Non-Interactive Mode**:
```bash
# Local configuration (repository-specific)
olaf seed --local --repo https://github.com/Amadeus-xDLC/genai.olaf --branch main --non-interactive

# Global configuration (user-wide)
olaf seed --global --repo https://github.com/Amadeus-xDLC/genai.olaf --branch main --non-interactive
```

This creates `olaf-config.json`:
```json
{
 "registryRepo": "https://github.com/Amadeus-xDLC/genai.olaf",
 "registryBranch": "main"
}
```

**Configuration Locations**:
- **Local**: `<repository-root>/olaf-config.json` (repository-specific)
- **Global**: `~/.olaf-global/olaf-config.json` (user-wide default)

## Usage

### Installation Workflow

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User
 participant CLI as OLAF CLI
 participant Config as Config Manager
 participant GitHub as GitHub API
 participant Syncer as Content Syncer
 participant FS as File System
 
 User->>CLI: olaf install
 CLI->>Config: Load registry config
 Config-->>CLI: Registry URL & branch
 
 CLI->>GitHub: Fetch collections.json
 GitHub-->>CLI: Available collections
 
 CLI->>User: Display interactive selection
 User->>CLI: Select collections
 
 CLI->>CLI: Resolve dependencies
 CLI->>GitHub: Fetch collection content
 GitHub-->>CLI: Competencies & skills
 
 CLI->>Syncer: Sync content to local
 Syncer->>FS: Write files
 FS-->>Syncer: Confirm writes
 
 Syncer-->>CLI: Sync complete
 CLI->>User: Installation successful
    %% Source: Architecture derived from repository structure analysis
```

### Command Reference

#### Install Command

Install OLAF competencies and skills into repositories.

**Interactive Mode** (default):
```bash
# Install with interactive collection selection
olaf install

# Install with custom registry
olaf install --registry-repo https://github.com/MyOrg/my-olaf-registry --branch main

# Verbose output for debugging
olaf install --verbose
```

**Non-Interactive Mode**:
```bash
# Install specific collections
olaf install --select core,git-workflow --non-interactive

# Dry-run to preview changes
olaf install --select core --dry-run --non-interactive

# Install with GitHub token
olaf install --select core --token ghp_your_token --non-interactive
```

**Multi-Repository Mode**:
```bash
# Install across all repositories in current tree
olaf install --multi

# Non-interactive multi-repo install
olaf install --multi --select core --non-interactive
```

**Available Flags**:
- `--config <path>` - Path to olaf-config.json
- `--registry-repo <url>` - Primary registry repository URL
- `--oss-url <url>` - OSS GitHub repository URL as fallback
- `--branch <name>` - Git branch for registry repo
- `--select <ids>` - Comma-separated collection IDs (non-interactive)
- `--non-interactive` - Non-interactive mode (requires --select)
- `--dry-run` - Preview changes without modifying files
- `--verbose` - Enable verbose logging
- `--token <token>` - GitHub token (overrides environment)
- `--remote-only` - Remote-only mode (default)
- `--allow-local` - Allow local fallbacks
- `--multi` - Install across multiple repositories
- `--version` - Print version and exit

#### List Command

List all available skills in the current repository.

```bash
# List all skills
olaf ls

# List with detailed information
olaf ls --verbose
```

#### Bundle Command

Create distribution bundles from local OLAF content.

**Requirements**:
- Must be run from within a repository with OLAF installed
- Requires `bundle.manifest.json` file

```bash
# Create distribution bundles
olaf bundle

# Verbose output
olaf bundle --verbose
```

**Output**:
- `olaf-bundle-<version>.zip` - ZIP archive
- `olaf-bundle-<version>.tar.gz` - TAR.GZ archive
- `olaf-bundle-<version>.sha256` - Checksum file

#### Seed Command

Configure registry repository and branch.

```bash
# Interactive local configuration
olaf seed --local

# Interactive global configuration
olaf seed --global

# Non-interactive configuration
olaf seed --local --repo https://github.com/Amadeus-xDLC/genai.olaf --branch main --non-interactive

# Configure both local and global
olaf seed --local --global --repo https://github.com/Amadeus-xDLC/genai.olaf --branch main --non-interactive
```

#### Distribute Command

Distribute OLAF across multiple repositories automatically.

```bash
# Interactive distribution
olaf distribute

# Non-interactive with specific collections
olaf distribute --select core,git-workflow --non-interactive

# Dry-run to preview
olaf distribute --select core --dry-run

# Verbose output
olaf distribute --verbose
```

## Testing

### Running Tests

**Run all tests**:
```bash
go test ./...
```

**Run tests with coverage**:
```bash
go test -coverprofile=coverage.out ./...
go tool cover -html=coverage.out
```

**Run specific package tests**:
```bash
# Test syncer package
go test ./internal/syncer

# Test with verbose output
go test -v ./internal/syncer
```

**Test Files**:
- `main_test.go` - Main package tests (Source: main_test.go)
- `internal/syncer/syncer_test.go` - Syncer package tests (Source: internal/syncer/syncer_test.go)

## Build and Distribution

### Building Binaries

The project includes build scripts for creating platform-specific binaries.

**Windows Build** (Source: build-binaries.ps1):
```powershell
.\build-binaries.ps1
```

**Unix/Linux/macOS Build** (Source: build-binaries.sh):
```bash
./build-binaries.sh
```

**Build Targets**:
- Windows (amd64)
- Linux (amd64)
- macOS (amd64, arm64)

**Build Output**:
```
bin/
├── olaf-windows-amd64.exe
├── olaf-linux-amd64
├── olaf-darwin-amd64
└── olaf-darwin-arm64
```

### Version Information

Build version information can be embedded at compile time:

```bash
go build -ldflags "-X main.buildVersion=1.0.0 -X main.buildCommit=$(git rev-parse HEAD) -X main.buildDate=$(date -u +%Y-%m-%dT%H:%M:%SZ)" -o olaf
```

Check version:
```bash
olaf --version
```

## Deployment Architecture

```mermaid
graph TB
 subgraph "Developer Workstation"
 DEV[Developer]
 CLI[OLAF CLI]
 end
 
 subgraph "Local Repositories"
 REPO1[Repository 1]
 REPO2[Repository 2]
 REPO3[Repository N]
 end
 
 subgraph "GitHub"
 REGISTRY[Registry Repository]
 CONTENT[Content Collections]
 end
 
 subgraph "Configuration"
 LOCAL_CFG[Local Config]
 GLOBAL_CFG[Global Config]
 end
 
 DEV --> CLI
 CLI --> LOCAL_CFG
 CLI --> GLOBAL_CFG
 
 CLI -->|Install| REPO1
 CLI -->|Install| REPO2
 CLI -->|Install| REPO3
 
 CLI -->|Fetch Collections| REGISTRY
 CLI -->|Fetch Content| CONTENT
 
 REGISTRY --> CONTENT
    %% Source: Architecture derived from repository structure analysis
```

## Support and Contributing

### Getting Help

- **Documentation**: Refer to README.md for detailed command usage (Source: README.md)
- **Issues**: Report bugs or request features via GitHub Issues
- **Version Information**: Run `olaf --version` to check your installation

### Contributing

Contributions are welcome! Please refer to CONTRIBUTING.md for guidelines on:
- Code style and conventions
- Testing requirements
- Pull request process
- Development workflow

(Source: CONTRIBUTING.md)

### Development

**Project Structure**:
- Keep internal packages focused and single-purpose
- Use Go standard library where possible
- Follow Go naming conventions and idioms
- Write tests for new functionality
- Update documentation for user-facing changes

**Testing**:
- Add unit tests for new functions
- Ensure existing tests pass before submitting PRs
- Aim for high code coverage on critical paths

---

*Generated from source code analysis - Version 0.0.2*