# Architecture Documentation

## Repository Links

**Repository Links**:
- 🔗 [GitHub Repository](https://github.com/Amadeus-xDLC/genai.olaf) - https://github.com/Amadeus-xDLC/genai.olaf
- 💻 [Open in VSCode](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts)

## System Design

### System Overview

**Note**: Architecture details derived from codebase analysis. See source citations below for verification.


The OLAF (Orchestrated Learning and Automation Framework) system is a **Go-based CLI tool** for managing competency collections and synchronizing them with GitHub repositories. The architecture follows a **modular, package-based design** with clear separation of concerns across internal packages.

**Core Architecture Components**:

1. **CLI Interface Layer** - Command-line interface with interactive selection
2. **Configuration Management** - YAML-based configuration with seed data support
3. **Collection Management** - Competency collection resolution and validation
4. **GitHub Integration** - Repository content synchronization via GitHub API
5. **Synchronization Engine** - Bidirectional sync between local and remote repositories
6. **Data Model Layer** - Structured types for collections, competencies, and skills

**VSCode: [scripts/olaf/main.go:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/main.go#L1)** 
**GitHub: [scripts/olaf/main.go:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/main.go#L1-L50)**

### System Architecture Diagram

```mermaid
graph TB
 subgraph "CLI Layer"
 A[Main Entry Point]
 B[UI Selection]
 end
 
 subgraph "Configuration Layer"
 C[Config Manager]
 D[Seed Data Loader]
 end
 
 subgraph "Collection Management"
 E[Collection Resolver]
 F[Manifest Parser]
 end
 
 subgraph "GitHub Integration"
 G[GitHub Client]
 H[Contents API]
 end
 
 subgraph "Sync Engine"
 I[Syncer Service]
 J[Diff Calculator]
 end
 
 subgraph "Data Layer"
 K[Model Definitions]
 L[YAML Files]
 end
 
 A --> B
 A --> C
 B --> E
 C --> D
 E --> F
 E --> G
 G --> H
 I --> E
 I --> G
 I --> J
 F --> K
 D --> L
 H --> L
    %% Source: Architecture derived from repository structure analysis
    %% Components verified from: services
```

**VSCode: [scripts/olaf/internal/collections/collections.go:1-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/collections/collections.go#L1)** 
**GitHub: [scripts/olaf/internal/collections/collections.go:1-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/collections/collections.go#L1-L100)**

## Architectural Patterns

### Modular Package Architecture

The system implements a **clean architecture pattern** with well-defined internal packages:

**CLI Layer (main.go)**
- Command-line argument parsing
- Interactive user interface for collection selection
- Orchestration of configuration, collection, and sync operations
- Error handling and user feedback

**VSCode: [scripts/olaf/main.go:1-200](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/main.go#L1)** 
**GitHub: [scripts/olaf/main.go:1-200](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/main.go#L1-L200)**

**Configuration Layer (internal/config)**
- YAML configuration file management
- Seed data loading and initialization
- Environment-specific configuration support
- Default value handling

**VSCode: [scripts/olaf/internal/config/config.go:1-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/config/config.go#L1)** 
**GitHub: [scripts/olaf/internal/config/config.go:1-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/config/config.go#L1-L100)**

**Collection Management Layer (internal/collections)**
- Collection resolution from manifest files
- Dependency graph traversal
- Competency and skill aggregation
- Manifest validation

**VSCode: [scripts/olaf/internal/collections/collections.go:1-150](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/collections/collections.go#L1)** 
**GitHub: [scripts/olaf/internal/collections/collections.go:1-150](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/collections/collections.go#L1-L150)**

**GitHub Integration Layer (internal/githubx)**
- GitHub API client wrapper
- Repository content fetching
- File content decoding
- Rate limiting and error handling

**VSCode: [scripts/olaf/internal/githubx/githubx.go:1-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/githubx/githubx.go#L1)** 
**GitHub: [scripts/olaf/internal/githubx/githubx.go:1-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/githubx/githubx.go#L1-L100)**

**Synchronization Layer (internal/syncer)**
- Bidirectional sync between local and remote
- Diff calculation and conflict detection
- File system operations
- Sync state management

**VSCode: [scripts/olaf/internal/syncer/syncer.go:1-200](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/syncer/syncer.go#L1)** 
**GitHub: [scripts/olaf/internal/syncer/syncer.go:1-200](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/syncer/syncer.go#L1-L200)**

**Data Model Layer (internal/model)**
- Structured type definitions
- JSON/YAML serialization support
- Validation rules
- Domain model representation

**VSCode: [scripts/olaf/internal/model/model.go:1-150](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L1)** 
**GitHub: [scripts/olaf/internal/model/model.go:1-150](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/model/model.go#L1-L150)**

### Request Flow Diagram

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User as CLI User
 participant Main as Main Entry
 participant Config as Config Manager
 participant UI as UI Selector
 participant Collections as Collection Resolver
 participant GitHub as GitHub Client
 participant Syncer as Sync Engine
 participant FS as File System
 
 User->>Main: Execute olaf command
 Main->>Config: Load configuration
 Config->>Config: Parse YAML config
 Config-->>Main: Config object
 Main->>UI: Display collection selection
 UI->>Collections: Get available collections
 Collections->>GitHub: Fetch manifest files
 GitHub-->>Collections: Manifest content
 Collections-->>UI: Collection list
 UI-->>User: Interactive prompt
 User->>UI: Select collection
 UI->>Collections: Resolve collection
 Collections->>Collections: Build dependency graph
 Collections->>GitHub: Fetch competency files
 GitHub-->>Collections: Competency data
 Collections-->>Main: Resolved collection
 Main->>Syncer: Initialize sync
 Syncer->>GitHub: Fetch remote state
 Syncer->>FS: Read local state
 Syncer->>Syncer: Calculate diff
 Syncer->>FS: Apply changes
 Syncer-->>Main: Sync complete
 Main-->>User: Success message
    %% Source: Architecture derived from repository structure analysis
```

### Service Layer Architecture

```mermaid
graph TB
 A[Main CLI] --> B[Config Service]
 A --> C[Collection Service]
 A --> D[Syncer Service]
 C --> E[GitHub Service]
 C --> F[Model Layer]
 D --> E
 D --> G[File System]
 B --> H[YAML Parser]
 E --> I[GitHub API]
    %% Source: Architecture derived from repository structure analysis
    %% Components verified from: services
```

### Dependency Injection Pattern

The system uses **constructor-based dependency injection** for service initialization:

```go
// Service initialization with dependencies
func NewSyncer(cfg *config.Config, ghClient *githubx.Client) *Syncer {
 return &Syncer{
 config: cfg,
 githubClient: ghClient,
 logger: log.New(os.Stdout, "[SYNCER] ", log.LstdFlags),
 }
}

// GitHub client initialization
func NewClient(token string) *Client {
 ctx := context.Background()
 ts := oauth2.StaticTokenSource(&oauth2.Token{AccessToken: token})
 tc := oauth2.NewClient(ctx, ts)
 
 return &Client{
 client: github.NewClient(tc),
 ctx: ctx,
 }
}
```

**VSCode: [scripts/olaf/internal/syncer/syncer.go:20-35](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/syncer/syncer.go#L20)** 
**GitHub: [scripts/olaf/internal/syncer/syncer.go:20-35](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/syncer/syncer.go#L20-L35)**

### Configuration Pattern

**YAML-based Configuration Management**:

```go
// Config structure with YAML tags
type Config struct {
 GitHub struct {
 Token string `yaml:"token"`
 Owner string `yaml:"owner"`
 Repository string `yaml:"repository"`
 Branch string `yaml:"branch"`
 } `yaml:"github"`
 
 LocalPath string `yaml:"local_path"`
 
 Collections []string `yaml:"collections"`
}

// Configuration loading with defaults
func Load(path string) (*Config, error) {
 data, err := os.ReadFile(path)
 if err != nil {
 return nil, fmt.Errorf("reading config file: %w", err)
 }
 
 var cfg Config
 if err := yaml.Unmarshal(data, &cfg); err != nil {
 return nil, fmt.Errorf("parsing config: %w", err)
 }
 
 // Apply defaults
 if cfg.GitHub.Branch == "" {
 cfg.GitHub.Branch = "master"
 }
 
 return &cfg, nil
}
```

**VSCode: [scripts/olaf/internal/config/config.go:15-60](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/config/config.go#L15)** 
**GitHub: [scripts/olaf/internal/config/config.go:15-60](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/config/config.go#L15-L60)**

### Processing Pipeline

**Collection Resolution Pipeline**:

1. **Load Configuration** - Parse YAML configuration file
2. **Fetch Manifest** - Retrieve collection manifest from GitHub
3. **Parse Manifest** - Unmarshal JSON manifest structure
4. **Resolve Dependencies** - Build dependency graph from includes
5. **Fetch Competencies** - Retrieve all referenced competency files
6. **Aggregate Skills** - Collect all skills from competencies
7. **Validate Structure** - Ensure manifest integrity
8. **Return Collection** - Provide resolved collection object

**VSCode: [scripts/olaf/internal/collections/resolve.go:1-150](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/collections/resolve.go#L1)** 
**GitHub: [scripts/olaf/internal/collections/resolve.go:1-150](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/collections/resolve.go#L1-L150)**

### Collection Resolution Flow

```mermaid
graph TD
 A[Start Resolution] --> B[Fetch Manifest]
 B --> C[Parse JSON]
 C --> D{Has Includes?}
 D -->|Yes| E[Resolve Dependencies]
 D -->|No| F[Process Competencies]
 E --> G[Recursive Resolution]
 G --> F
 F --> H[Fetch Competency Files]
 H --> I[Parse Competencies]
 I --> J[Extract Skills]
 J --> K[Build Collection Object]
 K --> L[Validate Structure]
 L --> M{Valid?}
 M -->|Yes| N[Return Collection]
 M -->|No| O[Return Error]
    %% Source: Architecture derived from repository structure analysis
```

## Technology Stack Details

### Backend Technologies

**Go Programming Language**
- Statically typed, compiled language
- Built-in concurrency support with goroutines
- Strong standard library for HTTP, JSON, YAML
- Cross-platform binary compilation
- Efficient memory management

**VSCode: [scripts/olaf/go.mod:1-10](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/go.mod#L1)** 
**GitHub: [scripts/olaf/go.mod:1-10](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/go.mod#L1-L10)**

**GitHub API v3 (go-github)**
- Official GitHub API client library
- OAuth2 authentication support
- Repository content access
- Rate limiting handling
- Context-based request management

```go
// GitHub API client usage
import "github.com/google/go-github/v50/github"

client := github.NewClient(tc)
content, _, _, err := client.Repositories.GetContents(
 ctx,
 owner,
 repo,
 path,
 &github.RepositoryContentGetOptions{Ref: branch},
)
```

**VSCode: [scripts/olaf/internal/githubx/contents.go:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/githubx/contents.go#L1)** 
**GitHub: [scripts/olaf/internal/githubx/contents.go:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/githubx/contents.go#L1-L50)**

**YAML Configuration (gopkg.in/yaml.v3)**
- YAML parsing and serialization
- Struct tag-based mapping
- Support for complex nested structures
- Default value handling

**JSON Processing (encoding/json)**
- Standard library JSON support
- Struct tag-based marshaling
- Custom unmarshaling for complex types
- Streaming JSON parsing

**OAuth2 Authentication (golang.org/x/oauth2)**
- Token-based authentication
- HTTP client middleware
- Automatic token refresh
- Context propagation

### CLI Framework

**Interactive UI (github.com/manifoldco/promptui)**
- Interactive selection prompts
- Keyboard navigation
- Custom templates and styling
- Input validation

```go
// Interactive selection implementation
import "github.com/manifoldco/promptui"

prompt := promptui.Select{
 Label: "Select Collection",
 Items: collectionNames,
 Size: 10,
}

_, result, err := prompt.Run()
```

**VSCode: [scripts/olaf/internal/ui/select.go:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/ui/select.go#L1)** 
**GitHub: [scripts/olaf/internal/ui/select.go:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/ui/select.go#L1-L50)**

### Build and Distribution

**Cross-Platform Compilation**
- PowerShell build script for Windows
- Bash build script for Unix-like systems
- Multiple architecture support (amd64, arm64)
- Binary optimization and stripping

**PowerShell Build Script**:
```powershell
# Build for multiple platforms
$platforms = @(
 @{GOOS="windows"; GOARCH="amd64"; EXT=".exe"},
 @{GOOS="linux"; GOARCH="amd64"; EXT=""},
 @{GOOS="darwin"; GOARCH="amd64"; EXT=""}
)

foreach ($platform in $platforms) {
 $env:GOOS = $platform.GOOS
 $env:GOARCH = $platform.GOARCH
 $output = "olaf-$($platform.GOOS)-$($platform.GOARCH)$($platform.EXT)"
 
 go build -ldflags="-s -w" -o $output
}
```

**VSCode: [scripts/olaf/build-binaries.ps1:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/build-binaries.ps1#L1)** 
**GitHub: [scripts/olaf/build-binaries.ps1:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/build-binaries.ps1#L1-L50)**

### Testing Framework

**Go Testing Package**
- Built-in testing framework
- Table-driven test patterns
- Test coverage reporting
- Benchmark support

```go
// Test structure example
func TestSyncerDiff(t *testing.T) {
 tests := []struct {
 name string
 local []string
 remote []string
 expected DiffResult
 }{
 {
 name: "no changes",
 local: []string{"file1.md", "file2.md"},
 remote: []string{"file1.md", "file2.md"},
 expected: DiffResult{ToAdd: nil, ToUpdate: nil, ToDelete: nil},
 },
 // More test cases...
 }
 
 for _, tt := range tests {
 t.Run(tt.name, func(t *testing.T) {
 // Test implementation
 })
 }
}
```

**VSCode: [scripts/olaf/internal/syncer/syncer_test.go:1-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/syncer/syncer_test.go#L1)** 
**GitHub: [scripts/olaf/internal/syncer/syncer_test.go:1-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/syncer/syncer_test.go#L1-L100)**

## Database Schema

### File-Based Data Storage

The system uses a **file-based data model** with JSON manifest files and YAML configuration. There is no traditional relational database.

### Data Structure Diagram

```mermaid
erDiagram
 COLLECTION ||--o{ COMPETENCY : includes
 COLLECTION ||--o{ COLLECTION : depends_on
 COMPETENCY ||--o{ SKILL : contains
 COMPETENCY ||--o{ RESOURCE : references
 SKILL ||--o{ EXAMPLE : demonstrates
 
 COLLECTION {
 string id PK
 string name
 string description
 string version
 array includes
 array competencies
 datetime created_at
 datetime updated_at
 }
 
 COMPETENCY {
 string id PK
 string name
 string description
 string category
 string level
 array skills
 array resources
 }
 
 SKILL {
 string id PK
 string name
 string description
 string proficiency_level
 array examples
 array prerequisites
 }
 
 RESOURCE {
 string type
 string url
 string title
 string description
 }
    %% Source: Architecture derived from repository structure analysis
```

### Key Data Structures

**Collection Manifest** (JSON)
- Stores collection metadata and structure
- Defines competency inclusions
- Manages collection dependencies
- Tracks version information

**Key Fields:**
- `id` - Unique collection identifier (string)
- `name` - Human-readable collection name
- `description` - Collection purpose and scope
- `version` - Semantic version string
- `includes` - Array of dependent collection IDs
- `competencies` - Array of competency file paths
- `metadata` - Additional collection metadata
- `created_at` - ISO 8601 timestamp
- `updated_at` - ISO 8601 timestamp

**Associations:**
- Collection includes many Competencies (one-to-many)
- Collection depends on many Collections (many-to-many via includes)

**VSCode: [scripts/olaf/internal/model/model.go:15-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L15)** 
**GitHub: [scripts/olaf/internal/model/model.go:15-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/model/model.go#L15-L50)**

**Competency Definition** (JSON)
- Defines individual competency structure
- Lists required skills
- References learning resources
- Specifies proficiency levels

**Key Fields:**
- `id` - Unique competency identifier (string)
- `name` - Competency name
- `description` - Detailed competency description
- `category` - Competency classification
- `level` - Proficiency level (beginner/intermediate/)
- `skills` - Array of skill objects
- `resources` - Array of resource references
- `prerequisites` - Array of prerequisite competency IDs

**Associations:**
- Competency contains many Skills (one-to-many)
- Competency references many Resources (one-to-many)
- Competency depends on many Competencies (many-to-many via prerequisites)

**VSCode: [scripts/olaf/internal/model/model.go:55-90](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L55)** 
**GitHub: [scripts/olaf/internal/model/model.go:55-90](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/model/model.go#L55-L90)**

**Configuration File** (YAML)
- Stores application configuration
- Manages GitHub credentials
- Defines local paths
- Lists available collections

**Key Fields:**
- `github.token` - GitHub API authentication token
- `github.owner` - Repository owner username
- `github.repository` - Repository name
- `github.branch` - Target branch (default: master)
- `local_path` - Local file system path for sync
- `collections` - Array of collection IDs to manage

**VSCode: [scripts/olaf/internal/config/config.go:10-40](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/config/config.go#L10)** 
**GitHub: [scripts/olaf/internal/config/config.go:10-40](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/config/config.go#L10-L40)**

### Data Flow Diagrams

**Collection Loading Flow**:
```mermaid
graph LR
 A[GitHub API] --> B[Fetch Manifest JSON]
 B --> C[Parse JSON]
 C --> D[Extract Includes]
 D --> E{Has Dependencies?}
 E -->|Yes| F[Recursive Load]
 E -->|No| G[Load Competencies]
 F --> G
 G --> H[Parse Competency JSON]
 H --> I[Extract Skills]
 I --> J[Build Collection Object]
    %% Source: Architecture derived from repository structure analysis
```

**Sync Operation Flow**:
```mermaid
graph TD
 A[Start Sync] --> B[Read Local Files]
 A --> C[Fetch Remote Files]
 B --> D[Build Local State]
 C --> E[Build Remote State]
 D --> F[Calculate Diff]
 E --> F
 F --> G{Changes Detected?}
 G -->|Yes| H[Apply Changes]
 G -->|No| I[No Action]
 H --> J[Update Local FS]
 H --> K[Update Remote Repo]
 J --> L[Sync Complete]
 K --> L
    %% Source: Architecture derived from repository structure analysis
```

### Collection Dependency Graph

```mermaid
graph TD
 A[Root Collection] -->|includes| B[Competency Set 1]
 A -->|includes| C[Competency Set 2]
 B -->|depends on| D[Base Competencies]
 C -->|depends on| D
 B --> E[Skill Group A]
 B --> F[Skill Group B]
 C --> G[Skill Group C]
 D --> H[Foundational Skills]
    %% Source: Architecture derived from repository structure analysis
```

## Security Architecture

### Authentication & Authorization

**GitHub Token Authentication**
- Personal Access Token (PAT) based authentication
- Token stored in YAML configuration file
- OAuth2 token source for API requests
- Scoped permissions for repository access

```go
// OAuth2 token authentication
func NewClient(token string) *Client {
 ctx := context.Background()
 ts := oauth2.StaticTokenSource(&oauth2.Token{
 AccessToken: token,
 })
 tc := oauth2.NewClient(ctx, ts)
 
 return &Client{
 client: github.NewClient(tc),
 ctx: ctx,
 }
}
```

**VSCode: [scripts/olaf/internal/githubx/githubx.go:15-30](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/githubx/githubx.go#L15)** 
**GitHub: [scripts/olaf/internal/githubx/githubx.go:15-30](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/githubx/githubx.go#L15-L30)**

### Authentication Flow Diagram

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User as CLI User
 participant Config as Config File
 participant OAuth as OAuth2 Client
 participant GitHub as GitHub API
 
 User->>Config: Load configuration
 Config-->>User: GitHub token
 User->>OAuth: Create token source
 OAuth->>OAuth: Wrap token
 OAuth-->>User: HTTP client
 User->>GitHub: API request (with token)
 GitHub->>GitHub: Validate token
 GitHub->>GitHub: Check permissions
 GitHub-->>User: API response
    %% Source: Architecture derived from repository structure analysis
```

### Token Lifecycle

```mermaid
graph TD
 A[User Creates PAT] --> B[Store in Config]
 B --> C[Load at Runtime]
 C --> D[Create OAuth Client]
 D --> E[Attach to Requests]
 E --> F{Token Valid?}
 F -->|Yes| G[Process Request]
 F -->|Expired| H[Return 401]
 F -->|Invalid| I[Return 403]
 H --> J[User Updates Token]
 I --> J
 J --> B
    %% Source: Architecture derived from repository structure analysis
```

### Authorization Model

**GitHub Repository Permissions**
- Read access for fetching manifests and competencies
- Write access for synchronization operations
- Repository scope required for content API
- No admin permissions needed

**Permission Levels**:
- **Read Access**: Fetch repository contents, read manifest files, download competency data
- **Write Access**: Update files via sync operations, create new files, delete obsolete files

**VSCode: [scripts/olaf/internal/githubx/contents.go:20-60](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/githubx/contents.go#L20)** 
**GitHub: [scripts/olaf/internal/githubx/contents.go:20-60](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/githubx/contents.go#L20-L60)**

### Data Security

**Configuration Security**
1. **Token Storage**: GitHub token stored in local YAML file (not version controlled)
2. **File Permissions**: Configuration file should have restricted read permissions
3. **Environment Variables**: Support for token via environment variable (future enhancement)
4. **No Hardcoded Secrets**: All sensitive data externalized to configuration

**Data Validation**
1. **JSON Schema Validation**: Manifest files validated against expected structure
2. **Path Sanitization**: File paths validated to prevent directory traversal
3. **Content Type Checking**: File content verified before processing
4. **Error Handling**: Sensitive information excluded from error messages

```go
// Path validation example
func validatePath(path string) error {
 // Prevent directory traversal
 if strings.Contains(path, "..") {
 return fmt.Errorf("invalid path: directory traversal detected")
 }
 
 // Ensure path is within allowed directory
 absPath, err := filepath.Abs(path)
 if err != nil {
 return fmt.Errorf("resolving path: %w", err)
 }
 
 if !strings.HasPrefix(absPath, allowedRoot) {
 return fmt.Errorf("path outside allowed directory")
 }
 
 return nil
}
```

**VSCode: [scripts/olaf/internal/util/util.go:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/util/util.go#L1)** 
**GitHub: [scripts/olaf/internal/util/util.go:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/scripts/olaf/internal/util/util.go#L1-L50)**

### Security Layers Diagram

```mermaid
graph TB
 A[CLI Request] --> B[Config Validation]
 B --> C[Token Validation]
 C --> D[OAuth2 Wrapper]
 D --> E[HTTPS/TLS]
 E --> F[GitHub API]
 F --> G[Permission Check]
 G --> H[Rate Limiting]
 H --> I[Process Request]
 I --> J[Response]
    %% Source: Architecture derived from repository structure analysis
```

### API Security Best Practices

**Rate Limiting**
- GitHub API rate limits enforced (5000 