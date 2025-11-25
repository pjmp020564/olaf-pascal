# OLAF - Orchestrated Library & Automation Framework

## Repository Links

- **GitHub Repository**: [https://github.com/Amadeus-xDLC/genai.olaf](https://github.com/Amadeus-xDLC/genai.olaf)
- **Open in VSCode**: [vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts)

## Overview

OLAF (Orchestrated Library & Automation Framework) is a command-line tool written in Go for managing and synchronizing competency collections from GitHub registries. It provides automated synchronization, collection management, and validation capabilities for distributed competency frameworks. The tool enables teams to maintain consistent competency definitions across multiple repositories through a centralized registry approach.

**Key Technologies**: Go 1.21, GitHub API, JSON Schema Validation, Archive Management (tar.gz, zip)

### System Architecture Overview

```mermaid
graph TB
 subgraph "CLI Layer"
 A[OLAF CLI]
 end
 
 subgraph "Core Operations"
 B[Sync Engine]
 C[Collection Manager]
 D[Config Manager]
 E[Validation Engine]
 end
 
 subgraph "External Services"
 F[GitHub API]
 G[Registry Repository]
 end
 
 subgraph "Local Storage"
 H[Local Config]
 I[Global Config]
 J[Cached Collections]
 end
 
 A --> B
 A --> C
 A --> D
 A --> E
 
 B --> F
 C --> F
 F --> G
 
 D --> H
 D --> I
 B --> J
    %% Source: Architecture derived from repository structure analysis
```

## Key Features

- **Registry Synchronization**: Automated sync of competency collections from GitHub registry repositories (Source: olaf/internal/syncer/syncer.go)
- **Collection Management**: Create, resolve, and manage competency collections with dependency tracking (Source: olaf/internal/collections/collections.go)
- **Multi-Scope Configuration**: Support for local (repository-level) and global (user-level) configuration management (Source: olaf/internal/config/config.go)
- **GitHub Integration**: Direct integration with GitHub API for content retrieval and repository operations (Source: olaf/internal/githubx/githubx.go)
- **Archive Handling**: Support for tar.gz and zip archive formats for collection distribution (Source: olaf/main.go)
- **Interactive UI**: Terminal-based selection menus for user-friendly collection management (Source: olaf/internal/ui/select.go)
- **Validation Framework**: JSON schema validation for competency manifests and collection structures (Source: scripts/validate-docs-structure.py)
- **Migration Tools**: Automated migration utilities for competency framework restructuring (Source: scripts/migration-to-v2/)
- **Cross-Platform Support**: Binary builds for Windows, Linux, and macOS (Source: olaf/build-binaries.ps1, olaf/build-binaries.sh)

### User Workflow

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User
 participant CLI as OLAF CLI
 participant Config as Config Manager
 participant GitHub as GitHub API
 participant Local as Local Storage
 
 User->>CLI: olaf seed --repo <url>
 CLI->>Config: Initialize configuration
 Config->>Local: Write olaf-config.json
 Config-->>CLI: Configuration saved
 CLI-->>User: Registry configured
 
 User->>CLI: olaf sync
 CLI->>Config: Load registry settings
 Config-->>CLI: Registry URL & branch
 CLI->>GitHub: Fetch collections list
 GitHub-->>CLI: Collections metadata
 CLI->>User: Display available collections
 User->>CLI: Select collection
 CLI->>GitHub: Download collection archive
 GitHub-->>CLI: Archive data
 CLI->>Local: Extract & validate
 Local-->>CLI: Collection ready
 CLI-->>User: Sync complete
    %% Source: Architecture derived from repository structure analysis
```

## Technology Stack

### Technology Stack Diagram

```mermaid
graph LR
 subgraph "Core Language"
 A[Go 1.21]
 end
 
 subgraph "External APIs"
 B[GitHub REST API]
 C[GitHub Contents API]
 end
 
 subgraph "Data Formats"
 D[JSON]
 E[YAML]
 F[Markdown]
 end
 
 subgraph "Archive Formats"
 G[tar.gz]
 H[zip]
 end
 
 subgraph "Scripting"
 I[Python 3.x]
 J[PowerShell]
 end
 
 A --> B
 A --> C
 A --> D
 A --> E
 A --> G
 A --> H
 I --> D
 J --> D
    %% Source: Architecture derived from repository structure analysis
```

### Backend
- **Go 1.21** - Core programming language for CLI tool (Source: olaf/go.mod)
- **net/http** - HTTP client for GitHub API communication (Source: olaf/main.go)
- **encoding/json** - JSON parsing and serialization (Source: olaf/main.go)
- **archive/tar** - TAR archive extraction (Source: olaf/main.go)
- **archive/zip** - ZIP archive extraction (Source: olaf/main.go)
- **compress/gzip** - GZIP compression handling (Source: olaf/main.go)
- **crypto/sha256** - Checksum validation (Source: olaf/main.go)
- **flag** - Command-line argument parsing (Source: olaf/main.go)

### Scripting & Automation
- **Python 3.x** - Migration and validation scripts (Source: scripts/)
- **PowerShell** - Windows automation scripts (Source: scripts/sync_competencies_to_pascal_clean.ps1)

### Data Formats
- **JSON** - Configuration files, manifests, and API responses (Source: olaf/bundle.manifest.json)
- **YAML** - Alternative configuration format support
- **Markdown** - Documentation and competency definitions (Source: scripts/migration-to-v2/*.md)

### Testing & Quality
- **Go testing** - Built-in Go test framework (Source: olaf/main_test.go, olaf/internal/syncer/syncer_test.go)
- **Coverage reports** - Test coverage tracking (Source: olaf/coverage.out)

### DevOps & Deployment
- **Cross-platform builds** - Windows, Linux, macOS binary generation (Source: olaf/build-binaries.ps1, olaf/build-binaries.sh)
- **GitHub Actions** - CI/CD pipeline integration potential
- **Binary distribution** - Standalone executable deployment (Source: olaf/olaf.exe)

## Project Structure

### Module Relationships

```mermaid
graph TD
 A[main.go] --> B[internal/syncer]
 A --> C[internal/collections]
 A --> D[internal/config]
 A --> E[internal/githubx]
 A --> F[internal/ui]
 A --> G[internal/model]
 A --> H[internal/util]
 
 B --> E
 B --> G
 C --> E
 C --> G
 D --> G
 
 I[scripts/] --> J[Migration Tools]
 I --> K[Validation Tools]
 I --> L[Sync Tools]
    %% Source: Architecture derived from repository structure analysis
```

```
genai.olaf/
├── .olaf/
│ └── core/
│ └── scripts/
│ ├── olaf/ # Main OLAF CLI tool
│ │ ├── internal/ # Internal packages
│ │ │ ├── collections/ # Collection management logic
│ │ │ │ ├── collections.go # Collection operations
│ │ │ │ └── resolve.go # Dependency resolution
│ │ │ ├── config/ # Configuration management
│ │ │ │ ├── config.go # Config loading/saving
│ │ │ │ └── seed.go # Registry initialization
│ │ │ ├── githubx/ # GitHub API integration
│ │ │ │ ├── githubx.go # API client
│ │ │ │ └── contents.go # Content retrieval
│ │ │ ├── model/ # Data models
│ │ │ │ └── model.go # Core data structures
│ │ │ ├── syncer/ # Synchronization engine
│ │ │ │ ├── syncer.go # Sync operations
│ │ │ │ └── syncer_test.go # Sync tests
│ │ │ ├── ui/ # User interface
│ │ │ │ └── select.go # Interactive selection
│ │ │ └── util/ # Utility functions
│ │ │ └── util.go # Helper functions
│ │ ├── main.go # CLI entry point
│ │ ├── main_test.go # Main tests
│ │ ├── go.mod # Go module definition
│ │ ├── bundle.manifest.json # Bundle manifest
│ │ ├── coverage.out # Test coverage data
│ │ ├── olaf.exe # Windows binary
│ │ ├── build-binaries.ps1 # Windows build script
│ │ ├── build-binaries.sh # Unix build script
│ │ ├── README.md # OLAF documentation
│ │ └── CONTRIBUTING.md # Contribution guidelines
│ │
│ ├── migration-to-v2/ # Migration utilities
│ │ ├── p1_migration_analyzer_enhanced.py
│ │ ├── p1_migration_executor.py
│ │ ├── p1_migration_executor_safe.py
│ │ ├── COMPETENCY-MIGRATION-PLAN.md
│ │ ├── RESTRUCTURE-DETAILED-TASKLIST.md
│ │ └── RESTRUCTURE-TO-SKILLS.md
│ │
│ ├── analyze-docs-coverage.ps1 # Documentation analysis
│ ├── check-all-packs.ps1 # Package validation
│ ├── create_collection.py # Collection creation
│ ├── fix-skill-manifests.py # Manifest repair
│ ├── generate-competency-docs.py # Documentation generation
│ ├── generate-skills-priorities.py # Priority generation
│ ├── migrate-manifest-schema.py # Schema migration
│ ├── migrate-manifests.py # Manifest migration
│ ├── select_collection.py # Collection selection
│ ├── sync_competencies_to_pascal_clean.ps1
│ ├── sync_competencies_to_pascal_clean.py
│ ├── update_manifest.py # Manifest updates
│ └── validate-docs-structure.py # Structure validation
```

**Directory Purposes**:

- **olaf/**: Main CLI tool written in Go for competency collection management
 - **internal/collections/**: Collection creation, resolution, and dependency management
 - **internal/config/**: Configuration file handling for local and global settings
 - **internal/githubx/**: GitHub API integration for repository and content operations
 - **internal/model/**: Data structures for collections, manifests, and configurations
 - **internal/syncer/**: Core synchronization engine for registry updates
 - **internal/ui/**: Terminal-based interactive user interface components
 - **internal/util/**: Shared utility functions for URL parsing and file operations

- **migration-to-v2/**: Tools and documentation for migrating competency frameworks to version 2 schema

- **scripts/**: Python and PowerShell automation scripts for:
 - Documentation generation and validation
 - Manifest schema migration and repair
 - Collection synchronization and management
 - Coverage analysis and reporting

## Getting Started

### Quick Start Flow

```mermaid
graph LR
 A[Install Go 1.21+] --> B[Clone Repository]
 B --> C[Build OLAF Binary]
 C --> D[Configure Registry]
 D --> E[Sync Collections]
 E --> F[Use Collections]
    %% Source: Architecture derived from repository structure analysis
```

### Prerequisites

- **Go** 1.21 or higher - Required for building and running OLAF CLI (Source: olaf/go.mod)
- **Git** - For repository cloning and version control
- **GitHub Personal Access Token** - Required for GitHub API access (classic token with `repo` scope)
- **Python 3.x** - Required for running migration and validation scripts (Source: scripts/)
- **PowerShell** - Required for Windows automation scripts (Source: scripts/*.ps1)

### Installation

1. **Clone the repository**:
```bash
git clone https://github.com/Amadeus-xDLC/genai.olaf.git
cd genai.olaf/.olaf/core/scripts/olaf
```

2. **Build the OLAF binary**:

**On Windows**:
```powershell
.\build-binaries.ps1
```

**On Linux/macOS**:
```bash
chmod +x build-binaries.sh
./build-binaries.sh
```

This generates platform-specific binaries:
- `olaf-windows-amd64.exe` (Windows)
- `olaf-linux-amd64` (Linux)
- `olaf-darwin-amd64` (macOS Intel)
- `olaf-darwin-arm64` (macOS Apple Silicon)

3. **Add OLAF to your PATH** (optional):

**Windows**:
```powershell
# Add the directory containing olaf.exe to your PATH environment variable
$env:PATH += ";C:\path\to\genai.olaf\.olaf\core\scripts\olaf"
```

**Linux/macOS**:
```bash
# Add to ~/.bashrc or ~/.zshrc
export PATH="$PATH:/path/to/genai.olaf/.olaf/core/scripts/olaf"
```

### Configuration

OLAF uses a two-tier configuration system:

1. **Local Configuration** (`olaf-config.json` in repository root):
 - Repository-specific registry settings
 - Takes precedence over global configuration

2. **Global Configuration** (`~/.olaf-global/olaf-config.json`):
 - User-wide default registry settings
 - Used when no local configuration exists

**Initialize Registry Configuration**:

```bash
# Configure local registry (repository-specific)
olaf seed --local --repo https://github.com/Amadeus-xDLC/genai.olaf@main

# Configure global registry (user-wide default)
olaf seed --global --repo https://github.com/Amadeus-xDLC/genai.olaf@main

# Non-interactive mode (CI/CD)
olaf seed --local --repo https://github.com/Amadeus-xDLC/genai.olaf@main --branch main --non-interactive
```

**Configuration File Format** (`olaf-config.json`):
```json
{
 "registry_repo_url": "https://github.com/Amadeus-xDLC/genai.olaf",
 "registry_branch": "main",
 "last_updated": "2024-01-15T10:30:00Z"
}
```

**Environment Variables**:

OLAF requires a GitHub Personal Access Token for API access:

```bash
# Set GitHub token (required)
export GITHUB_TOKEN=ghp_your_personal_access_token_here

# Windows PowerShell
$env:GITHUB_TOKEN="ghp_your_personal_access_token_here"
```

**Token Requirements**:
- Classic GitHub Personal Access Token
- Required scope: `repo` (Full control of private repositories)
- Generate at: https://github.com/settings/tokens

### Running the Application

**View Available Commands**:
```bash
olaf --help
```

**Initialize Registry** (first-time setup):
```bash
# Interactive mode - prompts for registry URL
olaf seed --local

# Non-interactive mode - specify all parameters
olaf seed --local --repo https://github.com/Amadeus-xDLC/genai.olaf@main --non-interactive
```

**Synchronize Collections**:
```bash
# Interactive sync - displays available collections for selection
olaf sync

# Non-interactive sync - specify collection name
olaf sync --collection my-collection --non-interactive

# Sync with custom output directory
olaf sync --output ./my-collections
```

**Create New Collection**:
```bash
# Interactive collection creation
olaf create

# Non-interactive with parameters
olaf create --name my-collection --description "My custom collection" --non-interactive
```

**List Available Collections**:
```bash
olaf list
```

**Version Information**:
```bash
olaf version
```

**Build Information**:
The OLAF binary includes build metadata that can be set during compilation:
- Version: 0.0.2 (default)
- Commit hash (set via `-ldflags` during build)
- Build date (set via `-ldflags` during build)

## API Documentation

OLAF is a command-line tool and does not expose HTTP APIs. However, it integrates with the following external APIs:

**GitHub REST API Integration**:
- **Repository Contents**: Fetch file contents from registry repositories (Source: olaf/internal/githubx/contents.go)
- **Repository Information**: Retrieve repository metadata and default branches (Source: olaf/internal/githubx/githubx.go)
- **Authentication**: Token-based authentication via `GITHUB_TOKEN` environment variable (Source: olaf/main.go)

**Internal Package APIs**:

1. **Syncer Package** (`internal/syncer`):
 - `Sync()`: Main synchronization function
 - `FetchCollections()`: Retrieve available collections from registry
 - `DownloadCollection()`: Download and extract collection archives

2. **Collections Package** (`internal/collections`):
 - `CreateCollection()`: Create new collection structure
 - `ResolveCollection()`: Resolve collection dependencies
 - `ValidateCollection()`: Validate collection manifest

3. **Config Package** (`internal/config`):
 - `LoadConfig()`: Load configuration from file
 - `SaveConfig()`: Save configuration to file
 - `SeedRegistry()`: Initialize registry configuration

4. **GitHub Package** (`internal/githubx`):
 - `GetContents()`: Fetch file contents from GitHub
 - `GetRepository()`: Retrieve repository information
 - `ParseGitHubURL()`: Parse GitHub repository URLs

## Testing

**Run All Tests**:
```bash
cd olaf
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
go test ./internal/syncer -v

# Test with race detection
go test -race ./...
```

**Test Files**:
- `olaf/main_test.go`: Main CLI functionality tests (Source: olaf/main_test.go)
- `olaf/internal/syncer/syncer_test.go`: Synchronization engine tests (Source: olaf/internal/syncer/syncer_test.go)

**Coverage Reports**:
- Current coverage data: `olaf/coverage.out` (Source: olaf/coverage.out)
- Syncer package coverage: `olaf/internal/syncer/coverage.out` (Source: olaf/internal/syncer/coverage.out)

**Python Script Testing**:

The repository includes Python scripts for migration and validation. Test these using:

```bash
# Validate documentation structure
python scripts/validate-docs-structure.py

# Test migration analyzer
python scripts/migration-to-v2/p1_migration_analyzer_enhanced.py

# Run manifest validation
python scripts/fix-skill-manifests.py --dry-run
```

## Deployment

### Deployment Architecture

```mermaid
graph TB
 subgraph "Development"
 DEV[Developer Machine]
 end
 
 subgraph "Build Process"
 BUILD[Build Scripts]
 GOOS[Cross-Platform Compilation]
 end
 
 subgraph "Artifacts"
 WIN[Windows Binary]
 LINUX[Linux Binary]
 MAC[macOS Binary]
 end
 
 subgraph "Distribution"
 REPO[GitHub Repository]
 RELEASE[GitHub Releases]
 end
 
 subgraph "End Users"
 USER1[Windows Users]
 USER2[Linux Users]
 USER3[macOS Users]
 end
 
 DEV --> BUILD
 BUILD --> GOOS
 GOOS --> WIN
 GOOS --> LINUX
 GOOS --> MAC
 
 WIN --> REPO
 LINUX --> REPO
 MAC --> REPO
 
 REPO --> RELEASE
 
 RELEASE --> USER1
 RELEASE --> USER2
 RELEASE --> USER3
    %% Source: Architecture derived from repository structure analysis
```

**Binary Distribution**:

OLAF is distributed as standalone binaries for multiple platforms. No external dependencies or runtime environments are required.

**Build Process**:

1. **Windows Build**:
```powershell
# Using PowerShell build script
.\build-binaries.ps1

# Manual build
$env:GOOS="windows"
$env:GOARCH="amd64"
go build -o olaf-windows-amd64.exe -ldflags "-X main.buildVersion=0.0.2 -X main.buildCommit=$(git rev-parse HEAD) -X main.buildDate=$(Get-Date -Format 'yyyy-MM-ddTHH:mm:ssZ')" .
```

2. **Linux/macOS Build**:
```bash
# Using shell build script
./build-binaries.sh

# Manual build for Linux
GOOS=linux GOARCH=amd64 go build -o olaf-linux-amd64 \
 -ldflags "-X main.buildVersion=0.0.2 -X main.buildCommit=$(git rev-parse HEAD) -X main.buildDate=$(date -u +%Y-%m-%dT%H:%M:%SZ)" .

# Manual build for macOS (Intel)
GOOS=darwin GOARCH=amd64 go build -o olaf-darwin-amd64 \
 -ldflags "-X main.buildVersion=0.0.2 -X main.buildCommit=$(git rev-parse HEAD) -X main.buildDate=$(date -u +%Y-%m-%dT%H:%M:%SZ)" .

# Manual build for macOS (Apple Silicon)
GOOS=darwin GOARCH=arm64 go build -o olaf-darwin-arm64 \
 -ldflags "-X main.buildVersion=0.0.2 -X main.buildCommit=$(git rev-parse HEAD) -X main.buildDate=$(date -u +%Y-%m-%dT%H:%M:%SZ)" .
```

**Build Scripts**:
- Windows: `olaf/build-binaries.ps1` (Source: olaf/build-binaries.ps1)
- Unix: `olaf/build-binaries.sh` (Source: olaf/build-binaries.sh)

**Deployment Targets**:

1. **Local Development**:
 - Build and run directly from source
 - Use `go run main.go` for development
 - Use `go build` for local binary

2. **Team Distribution**:
 - Commit built binaries to repository (Source: olaf/olaf.exe)
 - Share via internal artifact repository
 - Distribute via GitHub Releases

3. **CI/CD Integration**:
 - Use non-interactive mode: `olaf seed --non-interactive --repo <url>`
 - Set `GITHUB_TOKEN` in CI environment variables
 - Automate collection synchronization in pipelines

**Installation for End Users**:

1. Download appropriate binary for your platform
2. Make executable (Linux/macOS): `chmod +x olaf-*`
3. Move to PATH location or run directly
4. Set `GITHUB_TOKEN` environment variable
5. Run `olaf seed` to configure registry

**Version Management**:

Build version information is embedded during compilation:
```bash
# Set version during build
go build -ldflags "-X main.buildVersion=1.0.0 