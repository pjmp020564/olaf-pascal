# OLAF CLI Tool

**Repository Links:**
- **GitHub Repository**: [https://github.com/Amadeus-xDLC/genai.olaf](https://github.com/Amadeus-xDLC/genai.olaf)
- **Open in VSCode**: [vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf)

## Overview

OLAF (Orchestrated Language-Aware Framework) is a command-line tool written in Go for managing OLAF installations across Git repositories. It enables discovery, installation, bundling, and distribution of OLAF competencies and skills, providing a framework for orchestrating language-aware development workflows across single or multiple repositories.

**Key Technologies**: Go 1.21

### System Architecture Overview

```mermaid
graph TB
 subgraph "CLI Interface"
 CLI[OLAF CLI Tool]
 end
 
 subgraph "Core Commands"
 INSTALL[Install Command]
 LIST[List Command]
 BUNDLE[Bundle Command]
 SEED[Seed Command]
 end
 
 subgraph "Internal Services"
 CONFIG[Config Manager]
 GITHUB[GitHub Client]
 SYNCER[Content Syncer]
 COLLECT[Collections Resolver]
 end
 
 subgraph "External Resources"
 REGISTRY[(Registry Repo)]
 LOCAL[(Local Repos)]
 BUNDLE_OUT[Bundle Archives]
 end
 
 CLI --> INSTALL
 CLI --> LIST
 CLI --> BUNDLE
 CLI --> SEED
 
 INSTALL --> CONFIG
 INSTALL --> GITHUB
 INSTALL --> SYNCER
 INSTALL --> COLLECT
 
 SEED --> CONFIG
 LIST --> LOCAL
 BUNDLE --> LOCAL
 BUNDLE --> BUNDLE_OUT
 
 GITHUB --> REGISTRY
 SYNCER --> LOCAL
 CONFIG --> LOCAL
    %% Source: Architecture derived from repository structure analysis
```

## Key Features

### Repository Management
- **Multi-Repository Installation**: Install OLAF framework across multiple repositories automatically with `--multi` flag (Source: main.go)
- **Interactive Repository Selection**: Detect and select from multiple Git repositories in the current directory tree (Source: main.go)
- **Dry-Run Mode**: Preview installation changes without modifying local files using `--dry-run` flag (Source: main.go)

### Content Management
- **Collection-Based Installation**: Install specific competencies and skills by collection IDs (Source: internal/collections/collections.go)
- **Dependency Resolution**: Automatically resolve and install collection dependencies (Source: internal/collections/resolve.go)
- **Content Bundling**: Create ZIP and TAR.GZ distribution archives from local OLAF content (Source: main.go)
- **Manifest-Driven Bundling**: Use `bundle.manifest.json` to define bundled content structure (Source: main.go)

### Registry Configuration
- **Flexible Registry Sources**: Support for primary registry repositories with OSS fallback (Source: main.go)
- **Branch Selection**: Specify Git branch for registry repository access (Source: main.go)
- **Local and Global Configuration**: Seed registry configuration at repository or user level (Source: internal/config/seed.go)
- **Configuration Hierarchy**: Support for local `olaf-config.json` and global `~/.olaf-global/olaf-config.json` (Source: internal/config/config.go)

### GitHub Integration
- **GitHub API Client**: Fetch repository contents and metadata via GitHub API (Source: internal/githubx/githubx.go)
- **Token Authentication**: Support for GITHUB_TOKEN and GH_TOKEN environment variables (Source: main.go)
- **Content Retrieval**: Download files and directories from GitHub repositories (Source: internal/githubx/contents.go)

### User Experience
- **Interactive Mode**: Terminal-based UI for selecting collections and repositories (Source: internal/ui/select.go)
- **Non-Interactive Mode**: Automated installation with `--select` and `--non-interactive` flags (Source: main.go)
- **Verbose Logging**: Detailed operation logging with `--verbose` flag (Source: main.go)
- **Version Information**: Display build version, commit, and date with `--version` flag (Source: main.go)

## Technology Stack

### Technology Stack Diagram

```mermaid
graph LR
 subgraph "Core Language"
 GO[Go 1.21]
 end
 
 subgraph "Internal Packages"
 COLLECTIONS[Collections Package]
 CONFIG[Config Package]
 GITHUB[GitHub Client]
 MODEL[Model Package]
 SYNCER[Syncer Package]
 UI[UI Package]
 UTIL[Util Package]
 end
 
 subgraph "External Dependencies"
 GIT[Git CLI]
 GHAPI[GitHub API]
 end
 
 GO --> COLLECTIONS
 GO --> CONFIG
 GO --> GITHUB
 GO --> MODEL
 GO --> SYNCER
 GO --> UI
 GO --> UTIL
 
 GITHUB --> GHAPI
 SYNCER --> GIT
    %% Source: Architecture derived from repository structure analysis
    %% Components verified from: API endpoints
```

### Core Language
- **Go 1.21** - Primary programming language for CLI tool (Source: go.mod)

### Internal Packages
- **collections** - Collection management and dependency resolution (Source: internal/collections/)
- **config** - Configuration loading and seeding (Source: internal/config/)
- **githubx** - GitHub API client and content retrieval (Source: internal/githubx/)
- **model** - Data models for collections and configurations (Source: internal/model/)
- **syncer** - Content synchronization between registry and local repositories (Source: internal/syncer/)
- **ui** - Terminal UI for interactive selection (Source: internal/ui/)
- **util** - Utility functions for Git operations and URL parsing (Source: internal/util/)

### External Tools
- **Git** - Version control system for repository operations (Source: internal/util/util.go)
- **GitHub API** - Remote content retrieval and repository access (Source: internal/githubx/githubx.go)

### Build Tools
- **PowerShell** - Windows binary build script (Source: build-binaries.ps1)
- **Bash** - Unix/Linux binary build script (Source: build-binaries.sh)

## Project Structure

### Module Relationships

```mermaid
graph TD
 MAIN[main.go] --> COLLECTIONS
 MAIN --> CONFIG
 MAIN --> GITHUB
 MAIN --> SYNCER
 MAIN --> UI
 MAIN --> UTIL
 
 COLLECTIONS[Collections Package] --> MODEL
 CONFIG[Config Package] --> MODEL
 SYNCER[Syncer Package] --> GITHUB
 SYNCER --> UTIL
 
 GITHUB[GitHub Client] --> MODEL
 UI[UI Package] --> MODEL
    %% Source: Architecture derived from repository structure analysis
```

```
olaf/
├── main.go # CLI entry point and command handlers
├── go.mod # Go module dependencies
├── internal/ # Internal packages (not importable externally)
│ ├── collections/ # Collection management
│ │ ├── collections.go # Collection loading and validation
│ │ └── resolve.go # Dependency resolution logic
│ ├── config/ # Configuration management
│ │ ├── config.go # Config loading and merging
│ │ └── seed.go # Registry configuration seeding
│ ├── githubx/ # GitHub integration
│ │ ├── githubx.go # GitHub API client
│ │ └── contents.go # Content retrieval functions
│ ├── model/ # Data models
│ │ └── model.go # Collection and config structures
│ ├── syncer/ # Content synchronization
│ │ ├── syncer.go # Sync logic and file operations
│ │ └── syncer_test.go # Syncer unit tests
│ ├── ui/ # User interface
│ │ └── select.go # Interactive selection UI
│ └── util/ # Utility functions
│ └── util.go # Git operations and helpers
├── build-binaries.ps1 # Windows build script
├── build-binaries.sh # Unix/Linux build script
├── bundle.manifest.json # Bundle content manifest
├── README.md # User documentation
├── CONTRIBUTING.md # Contribution guidelines
└── olaf.exe # Compiled Windows binary
```

**Directory Purposes**:
- **main.go**: CLI entry point implementing all commands (install, ls, bundle, seed) with flag parsing and command routing
- **internal/collections/**: Manages collection definitions, validates collection IDs, and resolves dependencies between collections
- **internal/config/**: Handles loading of `olaf-config.json` from local and global locations, merges configurations, and seeds new registry settings
- **internal/githubx/**: Provides GitHub API client for fetching repository contents, downloading files, and handling authentication
- **internal/model/**: Defines data structures for collections (Collection, CollectionRef) and configurations (Config, ConfigRegistry)
- **internal/syncer/**: Synchronizes content from registry to local repositories, handles file copying, and manages `.olaf` directory structure
- **internal/ui/**: Implements terminal-based interactive selection UI for choosing collections and repositories
- **internal/util/**: Provides utility functions for Git operations (finding repos, checking Git status) and URL parsing

## Getting Started

### Quick Start Flow

```mermaid
graph LR
 A[Install Go 1.21+] --> B[Clone Repository]
 B --> C[Build Binary]
 C --> D[Set GitHub Token]
 D --> E[Run olaf install]
 E --> F[Select Collections]
 F --> G[OLAF Installed]
    %% Source: Architecture derived from repository structure analysis
```

### Prerequisites

- **Go** 1.21 or higher - Required for building from source (Source: go.mod)
- **Git** - Required for repository operations and multi-repo detection (Source: internal/util/util.go)
- **GitHub Token** (optional) - For accessing private registries or avoiding rate limits (Source: main.go)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/Amadeus-xDLC/genai.olaf.git
cd genai.olaf/.olaf/core/scripts/olaf
```

2. Build the binary:

**Windows (PowerShell)**:
```powershell
.\build-binaries.ps1
```

**Unix/Linux/macOS (Bash)**:
```bash
chmod +x build-binaries.sh
./build-binaries.sh
```

3. (Optional) Add to PATH:
```bash
# Unix/Linux/macOS
export PATH=$PATH:$(pwd)

# Windows (PowerShell)
$env:Path += ";$(pwd)"
```

### Configuration

OLAF supports two configuration levels:

**Local Configuration** (repository-specific):
Create `olaf-config.json` in your repository root:
```json
{
 "registry": {
 "repo": "https://github.com/Amadeus-xDLC/genai.olaf",
 "branch": "main"
 }
}
```

**Global Configuration** (user-level):
Create `~/.olaf-global/olaf-config.json`:
```json
{
 "registry": {
 "repo": "https://github.com/Amadeus-xDLC/genai.olaf",
 "branch": "main"
 }
}
```

**GitHub Token** (for private registries):
```bash
# Set environment variable
export GITHUB_TOKEN=ghp_your_token_here

# Or use GH_TOKEN
export GH_TOKEN=ghp_your_token_here
```

### Running the Application

**Install OLAF (Interactive Mode)**:
```bash
olaf install
```

**Install OLAF (Non-Interactive Mode)**:
```bash
olaf install --select core,git-workflow --non-interactive
```

**Install with Custom Registry**:
```bash
olaf install --registry-repo https://github.com/MyOrg/my-olaf-registry --branch main
```

**Install Across Multiple Repositories**:
```bash
olaf install --multi
```

**List Available Skills**:
```bash
olaf ls
olaf ls --verbose
```

**Create Distribution Bundle**:
```bash
olaf bundle
olaf bundle --output ./dist
```

**Seed Registry Configuration**:
```bash
# Local configuration
olaf seed --local --repo https://github.com/Amadeus-xDLC/genai.olaf@main

# Global configuration
olaf seed --global --repo https://github.com/Amadeus-xDLC/genai.olaf@main
```

**Dry-Run Mode** (preview changes):
```bash
olaf install --select core --dry-run
```

**Verbose Logging**:
```bash
olaf install --verbose
```

**Version Information**:
```bash
olaf --version
```

## Command Reference

### User Workflow Sequence

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User
 participant CLI as OLAF CLI
 participant Config as Config Manager
 participant GitHub as GitHub Client
 participant Syncer as Content Syncer
 participant Local as Local Repo

 User->>CLI: olaf install
 CLI->>Config: Load olaf-config.json
 Config-->>CLI: Registry settings
 CLI->>GitHub: Fetch collections.json
 GitHub-->>CLI: Available collections
 CLI->>User: Display collection options
 User->>CLI: Select collections
 CLI->>CLI: Resolve dependencies
 CLI->>GitHub: Download collection files
 GitHub-->>CLI: File contents
 CLI->>Syncer: Sync to local repo
 Syncer->>Local: Write to .olaf/ directory
 Local-->>Syncer: Success
 Syncer-->>CLI: Sync complete
 CLI-->>User: Installation complete
    %% Source: Architecture derived from repository structure analysis
```

### olaf install

Installs OLAF competencies and skills into the current repository or multiple repositories.

**Usage**:
```bash
olaf install [flags]
```

**Flags**:
- `--config <path>` - Path to olaf-config.json (default: auto-detect)
- `--registry-repo <url>` - Primary registry repository URL (overrides config)
- `--oss-url <url>` - OSS GitHub repository URL for fallback
- `--branch <name>` - Git branch for registry repo (requires --registry-repo)
- `--select <ids>` - Comma-separated collection IDs (e.g., "core,git-workflow")
- `--non-interactive` - Non-interactive mode (requires --select)
- `--dry-run` - Preview changes without modifying files
- `--verbose` - Enable detailed logging
- `--token <token>` - GitHub token (overrides GITHUB_TOKEN/GH_TOKEN)
- `--remote-only` - Remote-only mode (default)
- `--allow-local` - Allow local fallbacks
- `--multi` - Install across multiple repositories
- `--version` - Print version and exit

**Examples**:
```bash
# Interactive installation
olaf install

# Non-interactive with specific collections
olaf install --select core,git-workflow --non-interactive

# Custom registry with branch
olaf install --registry-repo https://github.com/MyOrg/registry --branch develop

# Dry-run preview
olaf install --select core --dry-run

# Multi-repository installation
olaf install --multi --select core

# Verbose logging
olaf install --verbose
```

### olaf ls

Lists all available skills in the current repository.

**Usage**:
```bash
olaf ls [flags]
```

**Flags**:
- `--verbose` - Show detailed skill information
- `--help` - Show help for ls

**Examples**:
```bash
# List all skills
olaf ls

# List with details
olaf ls --verbose
```

### olaf bundle

Creates distribution bundles (ZIP and TAR.GZ) from local OLAF repository content.

**Requirements**:
- Must be run from within a repository with OLAF installed
- Requires `bundle.manifest.json` file in `.olaf/core/scripts/olaf/`

**Usage**:
```bash
olaf bundle [flags]
```

**Flags**:
- `--output <dir>` - Output directory for bundle archives (default: current directory)
- `--verbose` - Enable detailed logging
- `--help` - Show help for bundle

**Examples**:
```bash
# Create bundle in current directory
olaf bundle

# Create bundle in specific directory
olaf bundle --output ./dist

# Verbose mode
olaf bundle --verbose
```

**Bundle Contents** (Source: bundle.manifest.json):
The bundle includes public competencies, skills, and reference materials as defined in the manifest file.

### olaf seed

Configures the registry repository and branch at local or global scope.

**Usage**:
```bash
olaf seed [flags]
```

**Flags**:
- `--repo <url>` - Registry repository URL (format: https://github.com/org/repo[@branch])
- `--branch <name>` - Registry branch (optional, defaults to repo default)
- `--local` - Write olaf-config.json to current repository root (default)
- `--global` - Write olaf-config.json to ~/.olaf-global
- `--non-interactive` - Require --repo flag, no prompts
- `--help` - Show help for seed

**Examples**:
```bash
# Interactive local configuration
olaf seed --local

# Non-interactive local configuration
olaf seed --local --repo https://github.com/Amadeus-xDLC/genai.olaf@main --non-interactive

# Global configuration
olaf seed --global --repo https://github.com/Amadeus-xDLC/genai.olaf --branch main

# Both local and global
olaf seed --local --global --repo https://github.com/MyOrg/registry
```

## Testing

**Run Unit Tests**:
```bash
go test ./...
```

**Run Tests with Coverage**:
```bash
go test -coverprofile=coverage.out ./...
go tool cover -html=coverage.out
```

**Run Specific Package Tests**:
```bash
# Test syncer package
go test ./internal/syncer/

# Test with verbose output
go test -v ./internal/syncer/
```

**Test Files**:
- `main_test.go` - Main package tests (Source: main_test.go)
- `internal/syncer/syncer_test.go` - Syncer package tests (Source: internal/syncer/syncer_test.go)

**Coverage Reports**:
- `coverage.out` - Root package coverage (Source: coverage.out)
- `internal/syncer/coverage.out` - Syncer package coverage (Source: internal/syncer/coverage.out)

## Deployment

### Deployment Architecture

```mermaid
graph TB
 subgraph "Build Process"
 SRC[Source Code]
 BUILD_WIN[Windows Build]
 BUILD_UNIX[Unix/Linux Build]
 end
 
 subgraph "Distribution"
 BIN_WIN[olaf.exe]
 BIN_UNIX[olaf binary]
 BUNDLE[Bundle Archives]
 end
 
 subgraph "Deployment Targets"
 DEV_WIN[Windows Workstations]
 DEV_UNIX[Unix/Linux Workstations]
 CI[CI/CD Pipelines]
 end
 
 SRC --> BUILD_WIN
 SRC --> BUILD_UNIX
 
 BUILD_WIN --> BIN_WIN
 BUILD_UNIX --> BIN_UNIX
 
 BIN_WIN --> DEV_WIN
 BIN_UNIX --> DEV_UNIX
 BIN_WIN --> CI
 BIN_UNIX --> CI
 
 SRC --> BUNDLE
 BUNDLE --> CI
    %% Source: Architecture derived from repository structure analysis
```

### Building Binaries

**Windows (PowerShell)**:
```powershell
.\build-binaries.ps1
```

The script builds binaries for:
- Windows (amd64)
- Linux (amd64)
- macOS (amd64, arm64)

**Unix/Linux/macOS (Bash)**:
```bash
chmod +x build-binaries.sh
./build-binaries.sh
```

**Manual Build**:
```bash
# Build for current platform
go build -o olaf

# Build with version information
go build -ldflags "-X main.buildVersion=0.0.2 -X main.buildCommit=$(git rev-parse HEAD) -X main.buildDate=$(date -u +%Y-%m-%dT%H:%M:%SZ)" -o olaf

# Cross-compile for specific platform
GOOS=linux GOARCH=amd64 go build -o olaf-linux-amd64
GOOS=windows GOARCH=amd64 go build -o olaf-windows-amd64.exe
GOOS=darwin GOARCH=arm64 go build -o olaf-darwin-arm64
```

### Distribution

**Bundle Creation**:
```bash
# Create distribution bundle
olaf bundle --output ./dist

# Bundle includes:
# - olaf-bundle-<version>.zip
# - olaf-bundle-<version>.tar.gz
# - SHA256 checksums
```

**CI/CD Integration**:
The OLAF CLI can be integrated into CI/CD pipelines for automated OLAF installation:

```yaml
# Example GitHub Actions workflow
- name: Install OLAF
 run: |
 curl -L https://github.com/Amadeus-xDLC/genai.olaf/releases/latest/download/olaf-linux-amd64 -o olaf
 chmod +x olaf
 ./olaf install --select core --non-interactive
```

### Installation Locations

**Recommended Installation**:
```bash
# Unix/Linux/macOS
sudo cp olaf /usr/local/bin/
sudo chmod +x /usr/local/bin/olaf

# Windows (PowerShell as Administrator)
Copy-Item olaf.exe C:\Windows\System32\
```

**User-Level Installation**:
```bash
# Unix/Linux/macOS
mkdir -p ~/.local/bin
cp olaf ~/.local/bin/
export PATH=$PATH:~/.local/bin

# Windows (PowerShell)
$userBin = "$env:USERPROFILE\bin"
New-Item -ItemType Directory -Force -Path $userBin
Copy-Item olaf.exe $userBin
[Environment]::SetEnvironmentVariable("Path", $env:Path + ";$userBin", "User")
```

## Support and Contributing

### Contributing

Please refer to [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on:
- Code style and conventions
- Submitting pull requests
- Reporting issues
- Development workflow

### Support

For issues, questions, or feature requests:
- **GitHub Issues**: [https://github.com/Amadeus-xDLC/genai.olaf/issues](https://github.com/Amadeus-xDLC/genai.olaf/issues)
- **Documentation**: [README.md](README.md)

### Version Information

Current version: **0.0.2** (Source: main.go)

To check your installed version:
```bash
olaf --version
```

---
*Generated from source code analysis*