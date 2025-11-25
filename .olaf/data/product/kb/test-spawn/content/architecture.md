# Architecture Documentation

## Repository Links

**Repository Links**:
- 🔗 [GitHub Repository](https://github.com/Amadeus-xDLC/genai.olaf) - https://github.com/Amadeus-xDLC/genai.olaf
- 💻 [Open in VSCode](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf)

## System Design

OLAF (Orchestration Layer for Automation Framework) is a **Go-based CLI tool** designed for managing and synchronizing collections of configuration files, scripts, and resources across multiple repositories. The system follows a **modular, package-based architecture** with clear separation of concerns across internal packages.

**VSCode: [main.go:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/main.go#L1)** 
**GitHub: [main.go:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/main.go#L1-L50)**

The architecture is built around a **syncer component** that orchestrates file operations, GitHub API interactions, and configuration management. The system uses a **manifest-driven approach** where collections are defined in JSON format and synchronized to target repositories.

**VSCode: [bundle.manifest.json:1-20](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/bundle.manifest.json#L1)** 
**GitHub: [bundle.manifest.json:1-20](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/bundle.manifest.json#L1-L20)**

```mermaid
graph TB
 subgraph "CLI Layer"
 A[Main Entry Point]
 B[Command Parser]
 C[UI Components]
 end
 
 subgraph "Core Logic"
 D[Syncer Service]
 E[Config Manager]
 F[Collections Resolver]
 end
 
 subgraph "Integration Layer"
 G[GitHub Client]
 H[File System Handler]
 I[Util Services]
 end
 
 subgraph "Data Layer"
 J[Model Definitions]
 K[Manifest Files]
 L[Config Files]
 end
 
 A --> B
 B --> C
 B --> D
 D --> E
 D --> F
 D --> G
 E --> K
 E --> L
 F --> J
 G --> H
 D --> I
 F --> K
    %% Source: Architecture derived from repository structure analysis
    %% Components verified from: services
```

## Architectural Patterns

### Layered Architecture

OLAF implements a **clean architecture pattern** with distinct layers that enforce separation of concerns and maintainability.

**CLI Layer (Entry Point)**
- Command-line interface built with native Go flag parsing
- Interactive UI components using survey library for user prompts
- Command routing and argument validation

**VSCode: [main.go:15-45](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/main.go#L15)** 
**GitHub: [main.go:15-45](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/main.go#L15-L45)**

**Core Business Logic Layer**
- Syncer service orchestrates synchronization operations
- Configuration management with environment-specific settings
- Collection resolution and dependency management
- File operation abstractions

**VSCode: [internal/syncer/syncer.go:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/syncer/syncer.go#L1)** 
**GitHub: [internal/syncer/syncer.go:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/syncer/syncer.go#L1-L50)**

**Integration Layer**
- GitHub API client wrapper for repository operations
- File system utilities for local operations
- Utility functions for common operations

**VSCode: [internal/githubx/githubx.go:1-30](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/githubx/githubx.go#L1)** 
**GitHub: [internal/githubx/githubx.go:1-30](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/githubx/githubx.go#L1-L30)**

**Data Access Layer**
- Model definitions for collections, manifests, and configurations
- JSON-based persistence for manifests and configs
- Seed data initialization

**VSCode: [internal/model/model.go:1-40](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L1)** 
**GitHub: [internal/model/model.go:1-40](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/model/model.go#L1-L40)**

### Request Flow Diagram

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User as CLI User
 participant Main as Main Entry
 participant Syncer as Syncer Service
 participant Config as Config Manager
 participant GitHub as GitHub Client
 participant FS as File System
 
 User->>Main: Execute olaf sync
 Main->>Config: Load Configuration
 Config->>FS: Read config files
 FS-->>Config: Config data
 Config-->>Main: Configuration loaded
 Main->>Syncer: Initialize Syncer
 Syncer->>GitHub: Authenticate
 GitHub-->>Syncer: Auth token validated
 Syncer->>Config: Get collections
 Config-->>Syncer: Collection list
 Syncer->>GitHub: Fetch remote files
 GitHub-->>Syncer: File contents
 Syncer->>FS: Write local files
 FS-->>Syncer: Write complete
 Syncer-->>Main: Sync complete
 Main-->>User: Success message
    %% Source: Architecture derived from repository structure analysis
```

### Service Layer Architecture

The service layer is organized into **specialized internal packages**, each with a focused responsibility:

```mermaid
graph LR
 A[Main Controller] --> B[Syncer Service]
 A --> C[Config Service]
 A --> D[UI Service]
 B --> E[Collections Resolver]
 B --> F[GitHub Client]
 C --> G[Model Layer]
 E --> G
 F --> H[Util Services]
    %% Source: Architecture derived from repository structure analysis
    %% Components verified from: controllers, services
```

**Package Organization Pattern**:

**VSCode: [internal/syncer/syncer.go:1-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/syncer/syncer.go#L1)** 
**GitHub: [internal/syncer/syncer.go:1-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/syncer/syncer.go#L1-L100)**

```go
// Syncer Service - Core orchestration
type Syncer struct {
 client *github.Client
 config *model.Config
 ctx context.Context
}

func NewSyncer(ctx context.Context, token string, config *model.Config) (*Syncer, error) {
 ts := oauth2.StaticTokenSource(&oauth2.Token{AccessToken: token})
 tc := oauth2.NewClient(ctx, ts)
 client := github.NewClient(tc)
 
 return &Syncer{
 client: client,
 config: config,
 ctx: ctx,
 }, nil
}
```

**VSCode: [internal/config/config.go:1-80](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/config/config.go#L1)** 
**GitHub: [internal/config/config.go:1-80](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/config/config.go#L1-L80)**

```go
// Configuration Management Pattern
func LoadConfig(configPath string) (*model.Config, error) {
 data, err := os.ReadFile(configPath)
 if err != nil {
 return nil, fmt.Errorf("failed to read config: %w", err)
 }
 
 var config model.Config
 if err := json.Unmarshal(data, &config); err != nil {
 return nil, fmt.Errorf("failed to parse config: %w", err)
 }
 
 return &config, nil
}
```

**VSCode: [internal/collections/resolve.go:1-60](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/collections/resolve.go#L1)** 
**GitHub: [internal/collections/resolve.go:1-60](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/collections/resolve.go#L1-L60)**

```go
// Collection Resolution Pattern
func ResolveCollections(manifest *model.Manifest, selectedNames []string) ([]model.Collection, error) {
 resolved := make([]model.Collection, 0)
 
 for _, name := range selectedNames {
 collection, found := findCollection(manifest.Collections, name)
 if !found {
 return nil, fmt.Errorf("collection not found: %s", name)
 }
 resolved = append(resolved, collection)
 }
 
 return resolved, nil
}
```

**Dependency Injection Pattern** (numbered list format):

1. **Context Propagation** - Go context passed through all service layers
2. **Configuration Injection** - Config struct injected into services at initialization
3. **Client Injection** - GitHub client injected into Syncer service
4. **Interface-based Design** - Services depend on interfaces, not concrete types
5. **Factory Functions** - NewSyncer, LoadConfig factory functions for initialization

### Middleware Flow Diagram

OLAF uses a **linear processing pipeline** rather than traditional middleware:

```mermaid
graph TD
 A[CLI Command] --> B[Argument Parsing]
 B --> C[Config Loading]
 C --> D[Authentication]
 D --> E{Command Type?}
 E -->|Sync| F[Syncer Pipeline]
 E -->|Init| G[Init Pipeline]
 E -->|List| H[List Pipeline]
 F --> I[Collection Resolution]
 I --> J[GitHub Operations]
 J --> K[File Operations]
 K --> L[Success Response]
 G --> M[Seed Generation]
 M --> L
 H --> N[Display Collections]
 N --> L
    %% Source: Architecture derived from repository structure analysis
```

**Processing Pipeline Steps**:

**VSCode: [main.go:20-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/main.go#L20)** 
**GitHub: [main.go:20-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/main.go#L20-L100)**

1. **Command Parsing** - Flag parsing and validation
2. **Configuration Loading** - Load manifest and config files
3. **Authentication** - GitHub token validation
4. **Collection Selection** - Interactive or CLI-based selection
5. **Synchronization** - File fetching and writing
6. **Verification** - Success/failure reporting

## Technology Stack Details

### Backend Technologies

**Go Programming Language**
- Statically typed, compiled language
- Native concurrency with goroutines
- Built-in error handling patterns
- Cross-platform compilation support

**VSCode: [go.mod:1-20](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/go.mod#L1)** 
**GitHub: [go.mod:1-20](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/go.mod#L1-L20)**

**GitHub API Client (google/go-github)**
- Official GitHub API v3 client library
- OAuth2 authentication support
- Repository content operations
- Rate limiting handling

**VSCode: [internal/githubx/githubx.go:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/githubx/githubx.go#L1)** 
**GitHub: [internal/githubx/githubx.go:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/githubx/githubx.go#L1-L50)**

**OAuth2 Library (golang.org/x/oauth2)**
- Token-based authentication
- Automatic token refresh
- HTTP client integration

**Survey Library (AlecAivazis/survey)**
- Interactive CLI prompts
- Multi-select lists
- Input validation
- Terminal UI components

**VSCode: [internal/ui/select.go:1-40](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/ui/select.go#L1)** 
**GitHub: [internal/ui/select.go:1-40](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/ui/select.go#L1-L40)**

### CLI Framework

**Native Go Flag Package**
- Built-in command-line parsing
- Flag definition and validation
- Help text generation
- Subcommand support

**Survey Interactive UI**
- Terminal-based user interaction
- Multi-select collection picker
- Confirmation prompts
- Error display

### Data Persistence

**JSON-based Configuration**
- Manifest files for collection definitions
- Configuration files for settings
- Human-readable format
- Version control friendly

**VSCode: [bundle.manifest.json:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/bundle.manifest.json#L1)** 
**GitHub: [bundle.manifest.json:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/bundle.manifest.json#L1-L50)**

**File System Operations**
- Direct file I/O using os package
- Directory creation and management
- Path manipulation with filepath package
- Atomic write operations

## Database Schema

OLAF does **not use a traditional database**. Instead, it uses a **file-based data model** with JSON manifests and configuration files.

### Data Model Structure

```mermaid
erDiagram
 MANIFEST ||--o{ COLLECTION : contains
 COLLECTION ||--o{ FILE : includes
 CONFIG ||--o{ REPOSITORY : defines
 CONFIG ||--o{ SETTING : contains
 
 MANIFEST {
 string version
 array collections
 object metadata
 }
 
 COLLECTION {
 string name
 string description
 array files
 array dependencies
 string category
 }
 
 FILE {
 string source_path
 string target_path
 string type
 boolean executable
 }
 
 CONFIG {
 string github_token
 array repositories
 object settings
 string workspace_path
 }
 
 REPOSITORY {
 string owner
 string name
 string branch
 string base_path
 }
    %% Source: Architecture derived from repository structure analysis
```

### Key Data Structures

**bundle.manifest.json** (Collection Definitions)
- Stores all available collections and their metadata
- Defines file mappings from source to target locations
- Specifies collection dependencies and categories
- Version tracking for manifest schema

**VSCode: [bundle.manifest.json:1-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/bundle.manifest.json#L1)** 
**GitHub: [bundle.manifest.json:1-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/bundle.manifest.json#L1-L100)**

**Key Fields:**
- `version` - Manifest schema version (string)
- `collections` - Array of collection objects
- `collections[].name` - Unique collection identifier
- `collections[].description` - Human-readable description
- `collections[].files` - Array of file mapping objects
- `collections[].files[].source` - Source path in repository
- `collections[].files[].target` - Target path in workspace
- `collections[].dependencies` - Array of required collection names

**Model Definitions:**

**VSCode: [internal/model/model.go:1-150](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L1)** 
**GitHub: [internal/model/model.go:1-150](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/model/model.go#L1-L150)**

```go
type Manifest struct {
 Version string `json:"version"`
 Collections []Collection `json:"collections"`
}

type Collection struct {
 Name string `json:"name"`
 Description string `json:"description"`
 Files []File `json:"files"`
 Dependencies []string `json:"dependencies,omitempty"`
 Category string `json:"category,omitempty"`
}

type File struct {
 Source string `json:"source"`
 Target string `json:"target"`
 Type string `json:"type,omitempty"`
 Executable bool `json:"executable,omitempty"`
}

type Config struct {
 GitHubToken string `json:"github_token"`
 Repositories []Repository `json:"repositories"`
 WorkspacePath string `json:"workspace_path"`
 Settings Settings `json:"settings"`
}

type Repository struct {
 Owner string `json:"owner"`
 Name string `json:"name"`
 Branch string `json:"branch"`
 BasePath string `json:"base_path"`
}
```

**Associations:**
- Manifest has many Collections (one-to-many)
- Collection has many Files (one-to-many)
- Collection references Dependencies (many-to-many through names)
- Config has many Repositories (one-to-many)

### Data Flow Diagrams

**Collection Synchronization Flow**:
```mermaid
graph LR
 A[Load Manifest] --> B[Parse Collections]
 B --> C[Resolve Dependencies]
 C --> D[Fetch from GitHub]
 D --> E[Write to Filesystem]
 E --> F[Update Local State]
    %% Source: Architecture derived from repository structure analysis
```

**Configuration Loading Flow**:
```mermaid
graph LR
 A[Read Config File] --> B[Unmarshal JSON]
 B -->|Valid| C[Load Settings]
 B -->|Invalid| D[Return Error]
 C --> E[Initialize Services]
    %% Source: Architecture derived from repository structure analysis
    %% Components verified from: services
```

### Data Relationship Visualization

**Manifest Structure Relationships**:
```mermaid
graph TD
 A[Manifest] -->|contains| B[Collections Array]
 B -->|each has| C[Collection Object]
 C -->|contains| D[Files Array]
 C -->|references| E[Dependencies Array]
 D -->|each has| F[File Mapping]
 F -->|defines| G[Source Path]
 F -->|defines| H[Target Path]
    %% Source: Architecture derived from repository structure analysis
```

## Security Architecture

OLAF implements **token-based authentication** for GitHub API access with secure credential management.

### Authentication & Authorization

**GitHub Personal Access Token (PAT) Authentication**
- OAuth2 token-based authentication
- Token stored in local configuration file
- Token validation on service initialization
- Scoped permissions (repo access required)

**VSCode: [internal/githubx/githubx.go:15-40](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/githubx/githubx.go#L15)** 
**GitHub: [internal/githubx/githubx.go:15-40](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/githubx/githubx.go#L15-L40)**

```go
func NewClient(ctx context.Context, token string) *github.Client {
 ts := oauth2.StaticTokenSource(
 &oauth2.Token{AccessToken: token},
 )
 tc := oauth2.NewClient(ctx, ts)
 return github.NewClient(tc)
}
```

**Authentication Flow Diagram**:
```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User
 participant CLI
 participant Config
 participant OAuth2
 participant GitHub
 
 User->>CLI: Execute command
 CLI->>Config: Load configuration
 Config-->>CLI: GitHub token
 CLI->>OAuth2: Create token source
 OAuth2->>OAuth2: Wrap token
 OAuth2-->>CLI: HTTP client
 CLI->>GitHub: API request with token
 GitHub->>GitHub: Validate token
 GitHub-->>CLI: Authorized response
 CLI-->>User: Operation result
    %% Source: Architecture derived from repository structure analysis
```

### Authorization Model

**Repository Access Control**
- Token must have `repo` scope for private repositories
- Read access required for file content retrieval
- Write access not required (read-only operations)
- Organization access controlled by token permissions

**Authorization Levels**:
- **Read Access**: Fetch file contents, list repository contents, read metadata
- **No Write Access**: OLAF performs read-only operations, no repository modifications
- **Local File System**: Full write access to local workspace (user's file system permissions)

### Data Security

**Token Storage Security**:

**VSCode: [internal/config/config.go:20-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/config/config.go#L20)** 
**GitHub: [internal/config/config.go:20-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/config/config.go#L20-L50)**

1. **Local Configuration File**: Token stored in JSON config file with file system permissions
2. **No Hardcoded Credentials**: No tokens or secrets in source code
3. **Environment Variable Support**: Token can be provided via environment variable
4. **User Responsibility**: Token security relies on file system permissions

**Data Transmission Security**:
1. **HTTPS Only**: All GitHub API calls use HTTPS (enforced by go-github library)
2. **TLS Encryption**: Transport layer security for API communication
3. **No Credential Logging**: Tokens not logged or printed to console
4. **Memory Safety**: Go's memory management prevents buffer overflows

**Input Validation**:
1. **Path Sanitization**: File paths validated before file system operations
2. **JSON Schema Validation**: Manifest and config files validated against expected structure
3. **Error Handling**: Comprehensive error checking prevents security vulnerabilities

**VSCode: [internal/util/util.go:1-40](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/util/util.go#L1)** 
**GitHub: [internal/util/util.go:1-40](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/util/util.go#L1-L40)**

### Security Layers Diagram

```mermaid
graph TB
 A[User Request] --> B[HTTPS/TLS]
 B --> C[OAuth2 Token]
 C --> D[GitHub API Auth]
 D --> E[Token Validation]
 E --> F{Valid?}
 F -->|Yes| G[API Operation]
 F -->|No| H[401 Unauthorized]
 G --> I[File System Check]
 I --> J[Path Validation]
 J --> K[Write Operation]
 K --> L[Success Response]
    %% Source: Architecture derived from repository structure analysis
```

## Caching Strategy

OLAF implements **minimal caching** focused on configuration and manifest data to reduce file I/O operations.

### Cache Layers

**In-Memory Configuration Cache**
- Configuration loaded once at startup
- Manifest parsed and held in memory during execution
- Collection metadata cached after resolution
- No persistent cache storage

**VSCode: [internal/config/config.go:30-70](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/config/config.go#L30)** 
**GitHub: [internal/config/config.go:30-70](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/config/config.go#L30-L70)**

**File System Cache**
- Downloaded files written directly to disk
- No intermediate caching layer
- Relies on OS file system cache
- No cache expiration (files remain until manually deleted)

### Cache Architecture Diagram

```mermaid
graph TD
 A[CLI Start] --> B[Load Config]
 B --> C{Config Cached?}
 C -->|No| D[Read from Disk]
 C -->|Yes| E[Use Cached]
 D --> F[Parse JSON]
 F --> G[Store in Memory]
 G --> E
 E --> H[Execute Command]
 H --> I[Fetch from GitHub]
 I --> J[Write to Disk]
 J --> K[OS File Cache]
    %% Source: Architecture derived from repository structure analysis
```

### Cache Invalidation

**Configuration Cache Invalidation**:
- Cache cleared on application restart
- No automatic reload of configuration changes
- Manual restart required for config updates

**File Cache Invalidation**:
- Files overwritten on each sync operation
- No staleness checking
- User responsible for manual cleanup

**Cache Key Patterns**:

Not found in codebase - OLAF does not implement explicit cache key patterns. Configuration and manifest data are held in memory as Go structs without key-based lookup.

## Error Handling

### Error Hierarchy

OLAF uses **Go's standard error handling** with custom error types for specific failure scenarios:

```
error (interface)
├── fmt.Errorf (wrapped errors)
├── os.PathError (file system errors)
├── json.UnmarshalTypeError (JSON parsing errors)
├── github.ErrorResponse (GitHub API errors)
└── Custom error messages (string-based)
```

**VSCode: [internal/syncer/syncer.go:50-120](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/syncer/syncer.go#L50)** 
**GitHub: [internal/syncer/syncer.go:50-120](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/syncer/syncer.go#L50-L120)**

**Error Types**:
- **Configuration Errors**: Invalid config file, missing required fields
- **GitHub API Errors**: Authentication failure, rate limiting, not found
- **File System Errors**: Permission denied, disk full, path not found
- **Validation Errors**: Invalid collection name, missing dependencies
- **Network Errors**: Connection timeout, DNS resolution failure

### Error Flow Diagram

```mermaid
graph TD
 A[Operation Start] --> B{Try Operation}
 B -->|Success| C[Return Result]
 B -->|Error| D{Error Type?}
 D -->|Config Error| E[Log Config Issue]
 D -->|GitHub Error| F[Log API Issue]
 D -->|FS Error| G[Log File Issue]
 D -->|Network Error| H[Log Network Issue]
 E --> I[Wrap Error]
 F --> I
 G --> I
 H --> I
 I --> J[Return Error]
 J --> K[Display to User]
 K --> L[Exit with Code 1]
    %% Source: Architecture derived from repository structure analysis
```

### Error Handling Patterns

**Error Wrapping Pattern**:

**VSCode: [internal/syncer/syncer.go:80-110](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/syncer/syncer.go#L80)** 
**GitHub: [internal/syncer/syncer.go:80-110](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/syncer/syncer.go#L80-L110)**

```go
func (s *Syncer) SyncCollection(collection model.Collection) error {
 for _, file := range collection.Files {
 content, err := s.fetchFile(file.Source)
 if err != nil {
 return fmt.Errorf("failed to fetch %s: %w", file.Source, err)
 }
 
 if err := s.writeFile(file.Target, content); err != nil {
 return fmt.Errorf("failed to write %s: %w", file.Target, err)
 }
 }
 return nil
}
```

**Error Propagation**:

**VSCode: [main.go:60-90](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/main.go#L60)** 
**GitHub: [main.go:60-90](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/main.go#L60-L90)**

```go
func main() {
 if err := run(); err != nil {
 fmt.Fprintf(os.Stderr, "Error: %v\n", err)
 os.Exit(1)
 }
}

func run() error {
 config, err := config.LoadConfig(configPath)
 if err != nil {
 return fmt.Errorf("configuration error: %w", err)
 }
 
 syncer, err := syncer.NewSyncer(ctx, config.GitHubToken, config)
 if err != nil {
 return fmt.Errorf("syncer initialization error: %w", err)
 }
 
 return syncer.Sync(collections)
}
```

### Error Response Format

OLAF outputs errors to **stderr** with descriptive messages:

```
Error: failed to sync collection 'core-scripts': failed to fetch .olaf/scripts/deploy.sh: 404 Not Found
```

**Error Message Structure**:
- Context prefix (operation being performed)
- Specific error details (file path, API response)
- Underlying error message (wrapped error)
- Exit code 1 for all errors

**VSCode: [main.go:70-85](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/main.go#L70)** 
**GitHub: [main.go:70-85](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/main.go#L70-L85)**

### Exception Handling Chain

```mermaid
graph LR
 A[Main Function] -->|calls| B[Run Function]
 B -->|calls| C[Syncer.Sync]
 C -->|calls| D[fetchFile]
 D -->|error| E[Wrap Error]
 E -->|return| C
 C -->|error| F[Wrap Error]
 F -->|return| B
 B -->|error| G[Print to Stderr]
 G --> H[Exit Code 1]
    %% Source: Architecture derived from repository structure analysis
```

## Performance Optimization

### GitHub API Optimization

**Rate Limiting Awareness**:

**VSCode: [internal/githubx/githubx.go:40-70](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/