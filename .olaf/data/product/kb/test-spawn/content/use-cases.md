# Use Cases Documentation

**Total Use Cases Documented**: 5

## Overview

This document describes the key functional use cases supported by the OLAF CLI Tool (Orchestrated Language-Aware Framework), including user interactions, system behaviors, and expected outcomes. OLAF is a command-line tool for managing OLAF installations across Git repositories, enabling discovery, installation, bundling, and distribution of OLAF competencies and skills.

Each use case includes detailed steps, API examples (where applicable), business rules, and expected outcomes to provide a comprehensive understanding of the system's capabilities.

### System State Diagram

```mermaid
stateDiagram-v2
 [*] --> Uninitialized: Fresh Repository
 Uninitialized --> Discovering: olaf install
 Discovering --> ConfigLoaded: Config Found
 Discovering --> DefaultConfig: No Config
 ConfigLoaded --> SelectingCollections: Interactive Mode
 DefaultConfig --> SelectingCollections: Interactive Mode
 ConfigLoaded --> Installing: Non-Interactive Mode
 DefaultConfig --> Installing: Non-Interactive Mode
 SelectingCollections --> Installing: User Selection
 Installing --> Validating: Fetch Collections
 Validating --> DryRun: --dry-run flag
 Validating --> Writing: Normal Mode
 DryRun --> Complete: Preview Only
 Writing --> Complete: Files Written
 Complete --> [*]
 
 Validating --> Error: Validation Failed
 Installing --> Error: Network/Auth Error
 Error --> [*]
    %% Source: Architecture derived from repository structure analysis
```

**Source Evidence:**
- **VSCode: [README.md:1-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L1)**
- **GitHub: [README.md:1-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L1-L100)**

---

## Use Case 1: OLAF Framework Installation (Interactive Mode)

**Description**: Install OLAF competencies and skills into a Git repository through an interactive selection process. The system discovers available collections from configured registries, presents them to the user for selection, and installs the chosen competencies into the repository's `.olaf` directory structure.

**Actors**: 
- Developer/DevOps Engineer (authenticated Git user)
- OLAF CLI System
- GitHub Registry (primary or OSS fallback)

**Preconditions**: 
- User is in a valid Git repository directory
- Git is installed and accessible
- Network connectivity to GitHub (or configured registry)
- Optional: GitHub token for private repositories (GITHUB_TOKEN or GH_TOKEN environment variable)
- Optional: `olaf-config.json` exists in repository root

### User Journey Diagram

```mermaid
journey
 title OLAF Interactive Installation Journey
 section Discovery
 Navigate to repo: 5: Developer
 Run olaf install: 5: Developer
 System loads config: 4: System
 section Selection
 Display collections: 5: System
 Review options: 4: Developer
 Select collections: 5: Developer
 section Installation
 Validate selection: 4: System
 Fetch competencies: 3: System
 Write to .olaf: 4: System
 section Completion
 Display success: 5: System
 Verify installation: 5: Developer
    %% Source: Architecture derived from repository structure analysis
```

### Workflow Diagram

```mermaid
flowchart TD
 Start([Developer runs 'olaf install']) --> CheckRepo{Valid Git Repo?}
 CheckRepo -->|No| ErrorRepo[Error: Not a Git repository]
 CheckRepo -->|Yes| LoadConfig[Load olaf-config.json]
 LoadConfig --> ConfigExists{Config Found?}
 ConfigExists -->|No| UseDefaults[Use default registry settings]
 ConfigExists -->|Yes| ParseConfig[Parse registry configuration]
 UseDefaults --> FetchCollections
 ParseConfig --> FetchCollections[Fetch collections from registry]
 FetchCollections --> AuthCheck{Auth Required?}
 AuthCheck -->|Yes| CheckToken{Token Available?}
 CheckToken -->|No| ErrorAuth[Error: GitHub token required]
 CheckToken -->|Yes| Authenticate[Authenticate with token]
 AuthCheck -->|No| Authenticate
 Authenticate --> DisplayCollections[Display available collections]
 DisplayCollections --> UserSelect[User selects collections]
 UserSelect --> ValidateSelection{Valid Selection?}
 ValidateSelection -->|No| ErrorSelection[Error: Invalid collection IDs]
 ValidateSelection -->|Yes| FetchCompetencies[Fetch competency files]
 FetchCompetencies --> NetworkCheck{Network Success?}
 NetworkCheck -->|No| ErrorNetwork[Error: Failed to fetch files]
 NetworkCheck -->|Yes| WriteFiles[Write to .olaf directory]
 WriteFiles --> Success[Display success message]
 Success --> End([Installation Complete])
 ErrorRepo --> End
 ErrorAuth --> End
 ErrorSelection --> DisplayCollections
 ErrorNetwork --> End
    %% Source: Architecture derived from repository structure analysis
```

**Main Flow**:
1. Developer navigates to target Git repository directory
2. Developer executes `olaf install` command without flags (interactive mode)
3. System validates current directory is a Git repository
4. System searches for `olaf-config.json` in repository root
5. System loads registry configuration (primary repo, secondary repos, OSS fallback settings)
6. System connects to configured registry repository (default: primary registry or OSS GitHub)
7. System fetches `collections.json` file from registry
8. System parses available collections with IDs, names, descriptions, and competency lists
9. System displays interactive menu of available collections to user
10. User reviews collection descriptions and selects desired collections (by ID)
11. System validates selected collection IDs exist in registry
12. System fetches competency files for selected collections from registry
13. System creates `.olaf` directory structure in repository if not exists
14. System writes competency files to appropriate subdirectories under `.olaf`
15. System displays success message with installed collection details
16. System exits with status code 0

**Alternative Flows**:
- **3a. Not a Git Repository**: Display error "Not a valid Git repository" and exit with code 1
- **6a. Network Failure**: Display error "Failed to connect to registry" and exit with code 1
- **6b. Authentication Required**: Check for GITHUB_TOKEN/GH_TOKEN environment variable, fail if missing for private repos
- **7a. Collections File Not Found**: Display error "Registry does not contain collections.json" and exit with code 1
- **11a. Invalid Collection ID**: Display error "Collection ID not found: {id}" and re-prompt user
- **12a. Competency File Missing**: Display warning "Competency {name} not found in registry" and continue with available files
- **14a. Write Permission Denied**: Display error "Cannot write to .olaf directory" and exit with code 1

**Postconditions**: 
- `.olaf` directory exists in repository root
- Selected competency files written to `.olaf` subdirectories
- Repository contains functional OLAF framework installation
- User can list installed skills with `olaf list`

**CLI Command**: `olaf install`

**Command Example**:
```bash
# Interactive installation with default settings
olaf install

# Interactive with verbose output
olaf install --verbose

# Interactive with custom registry
olaf install --registry-repo https://github.com/MyOrg/my-olaf-registry --branch main
```

**Output Example**:
```
Loading OLAF registry...
Found 5 collections:

1. core - Core OLAF Framework
 Description: Essential OLAF competencies and base skills
 Competencies: [base, logging, config]

2. git-workflow - Git Workflow Automation
 Description: Git-based workflow and CI/CD skills
 Competencies: [git-ops, ci-cd, branching]

Select collections (comma-separated IDs): 1,2

Installing collections: core, git-workflow
Fetching competencies from registry...
Writing files to .olaf/...
✓ Installed 6 competencies
✓ Installation complete
```

**Business Rules**:
- Repository must be a valid Git repository (contains `.git` directory)
- Registry must contain valid `collections.json` file with collection definitions
- Collection IDs must be unique within registry
- Competency files must follow OLAF naming conventions
- Private registries require valid GitHub token authentication
- Installation overwrites existing files in `.olaf` directory (no merge)
- System uses remote-only mode by default (no local fallbacks unless `--allow-local` flag)
- Interactive mode is default behavior (no `--non-interactive` flag)

**Source Evidence:**
- **VSCode: [README.md:11-52](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L11)**
- **GitHub: [README.md:11-52](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L11-L52)**
- **VSCode: [internal/model/model.go:3-28](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L3)**
- **GitHub: [internal/model/model.go:3-28](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/model/model.go#L3-L28)**

---

## Use Case 2: OLAF Framework Installation (Non-Interactive Mode)

**Description**: Install OLAF competencies and skills into a Git repository using pre-specified collection IDs without user interaction. This mode is designed for automation, CI/CD pipelines, and scripted deployments where manual selection is not possible or desired.

**Actors**: 
- CI/CD Pipeline / Automation Script
- OLAF CLI System
- GitHub Registry (primary or OSS fallback)

**Preconditions**: 
- User/script is in a valid Git repository directory
- Collection IDs are known in advance
- Git is installed and accessible
- Network connectivity to GitHub (or configured registry)
- Optional: GitHub token for private repositories
- `--select` flag provided with comma-separated collection IDs
- `--non-interactive` flag provided

### User Journey Diagram

```mermaid
journey
 title OLAF Non-Interactive Installation Journey
 section Automation Setup
 Configure CI/CD: 5: DevOps
 Set collection IDs: 5: DevOps
 Set environment vars: 4: DevOps
 section Execution
 Trigger pipeline: 5: CI/CD
 Run olaf install: 5: CI/CD
 Validate collections: 4: System
 section Installation
 Fetch competencies: 3: System
 Write to .olaf: 4: System
 Verify success: 5: System
 section Completion
 Log results: 5: CI/CD
 Continue pipeline: 5: CI/CD
    %% Source: Architecture derived from repository structure analysis
```

### Workflow Diagram

```mermaid
flowchart TD
 Start([CI/CD triggers 'olaf install --select core,git --non-interactive']) --> CheckFlags{Required Flags?}
 CheckFlags -->|Missing --select| ErrorFlags[Error: --select required in non-interactive mode]
 CheckFlags -->|Present| CheckRepo{Valid Git Repo?}
 CheckRepo -->|No| ErrorRepo[Error: Not a Git repository]
 CheckRepo -->|Yes| LoadConfig[Load olaf-config.json]
 LoadConfig --> ParseSelect[Parse --select collection IDs]
 ParseSelect --> FetchCollections[Fetch collections.json from registry]
 FetchCollections --> AuthCheck{Auth Required?}
 AuthCheck -->|Yes| CheckToken{Token Available?}
 CheckToken -->|No| ErrorAuth[Error: GitHub token required]
 CheckToken -->|Yes| Authenticate[Authenticate with token]
 AuthCheck -->|No| Authenticate
 Authenticate --> ValidateIDs{All IDs Valid?}
 ValidateIDs -->|No| ErrorInvalidID[Error: Invalid collection ID]
 ValidateIDs -->|Yes| FetchCompetencies[Fetch competency files]
 FetchCompetencies --> NetworkCheck{Network Success?}
 NetworkCheck -->|No| ErrorNetwork[Error: Failed to fetch files]
 NetworkCheck -->|Yes| WriteFiles[Write to .olaf directory]
 WriteFiles --> LogSuccess[Log installation details]
 LogSuccess --> Success[Exit code 0]
 Success --> End([Complete])
 ErrorFlags --> End
 ErrorRepo --> End
 ErrorAuth --> End
 ErrorInvalidID --> End
 ErrorNetwork --> End
    %% Source: Architecture derived from repository structure analysis
```

**Main Flow**:
1. CI/CD pipeline or script executes `olaf install --select <ids> --non-interactive`
2. System validates required flags are present (`--select` and `--non-interactive`)
3. System validates current directory is a Git repository
4. System parses comma-separated collection IDs from `--select` flag
5. System loads registry configuration from `olaf-config.json` or uses defaults
6. System connects to configured registry repository
7. System fetches `collections.json` file from registry
8. System validates all specified collection IDs exist in registry
9. System fetches competency files for specified collections (no user interaction)
10. System creates `.olaf` directory structure if not exists
11. System writes competency files to appropriate subdirectories
12. System logs installation details to stdout (for CI/CD capture)
13. System exits with status code 0 on success

**Alternative Flows**:
- **2a. Missing --select Flag**: Display error "--select required in non-interactive mode" and exit with code 1
- **2b. Missing --non-interactive Flag**: System enters interactive mode (Use Case 1)
- **3a. Not a Git Repository**: Display error and exit with code 1
- **8a. Invalid Collection ID**: Display error "Collection not found: {id}" and exit with code 1 (no retry)
- **9a. Network Failure**: Display error "Failed to fetch competencies" and exit with code 1
- **9b. Authentication Failure**: Display error "GitHub token invalid or missing" and exit with code 1
- **11a. Write Permission Denied**: Display error "Cannot write to .olaf directory" and exit with code 1

**Postconditions**: 
- `.olaf` directory exists with specified competencies installed
- CI/CD pipeline receives exit code 0 (success) or non-zero (failure)
- Installation details logged to stdout for pipeline capture
- No user interaction occurred during installation

**CLI Command**: `olaf install --select <ids> --non-interactive`

**Command Example**:
```bash
# Non-interactive installation with specific collections
olaf install --select core,git-workflow --non-interactive

# Non-interactive with custom registry and token
olaf install --select core,git-workflow --non-interactive \
 --registry-repo https://github.com/MyOrg/my-registry \
 --branch main \
 --token $GITHUB_TOKEN

# Non-interactive with verbose logging for debugging
olaf install --select core --non-interactive --verbose
```

**Output Example**:
```
Loading OLAF registry...
Validating collection IDs: core, git-workflow
Fetching competencies from registry...
Installing collection: core
 - Competency: base
 - Competency: logging
 - Competency: config
Installing collection: git-workflow
 - Competency: git-ops
 - Competency: ci-cd
 - Competency: branching
Writing files to .olaf/...
✓ Installed 6 competencies in 2 collections
✓ Installation complete
```

**Business Rules**:
- `--select` flag is REQUIRED when `--non-interactive` flag is present
- Collection IDs must be comma-separated without spaces (e.g., "core,git,docker")
- All specified collection IDs must exist in registry (fail-fast on first invalid ID)
- No user prompts or interactive menus allowed in non-interactive mode
- Exit code must be 0 for success, non-zero for any failure (CI/CD integration)
- Verbose logging (`--verbose`) recommended for CI/CD debugging
- Installation is atomic: either all collections install or none (rollback on failure)
- System must log all actions to stdout for CI/CD pipeline capture

**Source Evidence:**
- **VSCode: [README.md:34-52](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L34)**
- **GitHub: [README.md:34-52](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L34-L52)**

---

## Use Case 3: Dry-Run Installation Preview

**Description**: Preview OLAF installation changes without modifying local files. This use case allows users to validate their collection selections, verify registry connectivity, and review what files would be installed before committing to actual installation. Useful for testing configurations and understanding installation impact.

**Actors**: 
- Developer/DevOps Engineer (planning installation)
- OLAF CLI System
- GitHub Registry (read-only access)

**Preconditions**: 
- User is in a valid Git repository directory
- Git is installed and accessible
- Network connectivity to GitHub (or configured registry)
- Optional: GitHub token for private repositories
- `--dry-run` flag provided

### User Journey Diagram

```mermaid
journey
 title Dry-Run Installation Preview Journey
 section Planning
 Review collections: 4: Developer
 Decide on selection: 4: Developer
 Run dry-run: 5: Developer
 section Preview
 System validates: 4: System
 Fetch metadata: 3: System
 Display plan: 5: System
 section Decision
 Review output: 5: Developer
 Verify correctness: 4: Developer
 Decide to proceed: 5: Developer
 section Execution
 Run actual install: 5: Developer
    %% Source: Architecture derived from repository structure analysis
```

### Workflow Diagram

```mermaid
flowchart TD
 Start([Developer runs 'olaf install --dry-run']) --> CheckRepo{Valid Git Repo?}
 CheckRepo -->|No| ErrorRepo[Error: Not a Git repository]
 CheckRepo -->|Yes| LoadConfig[Load olaf-config.json]
 LoadConfig --> Interactive{Interactive Mode?}
 Interactive -->|Yes| DisplayCollections[Display collections menu]
 Interactive -->|No| ParseSelect[Parse --select IDs]
 DisplayCollections --> UserSelect[User selects collections]
 UserSelect --> ValidateSelection
 ParseSelect --> ValidateSelection{Valid IDs?}
 ValidateSelection -->|No| ErrorInvalidID[Error: Invalid collection ID]
 ValidateSelection -->|Yes| FetchMetadata[Fetch collection metadata]
 FetchMetadata --> NetworkCheck{Network Success?}
 NetworkCheck -->|No| ErrorNetwork[Error: Failed to fetch metadata]
 NetworkCheck -->|Yes| BuildPlan[Build installation plan]
 BuildPlan --> DisplayPlan[Display what would be installed]
 DisplayPlan --> ShowFiles[Show file paths and sizes]
 ShowFiles --> ShowSummary[Show summary statistics]
 ShowSummary --> NoWrite[DO NOT write any files]
 NoWrite --> Success[Exit with code 0]
 Success --> End([Preview Complete])
 ErrorRepo --> End
 ErrorInvalidID --> End
 ErrorNetwork --> End
    %% Source: Architecture derived from repository structure analysis
```

**Main Flow**:
1. Developer executes `olaf install --dry-run` (with or without `--select`)
2. System validates current directory is a Git repository
3. System loads registry configuration from `olaf-config.json` or defaults
4. If interactive mode: System displays collection menu and user selects collections
5. If non-interactive mode: System parses collection IDs from `--select` flag
6. System validates selected collection IDs exist in registry
7. System fetches collection metadata and competency file lists from registry
8. System builds installation plan showing what would be installed
9. System displays detailed preview:
 - Collection names and descriptions
 - List of competency files to be installed
 - Target file paths under `.olaf` directory
 - File sizes and total installation size
 - Any existing files that would be overwritten
10. System displays summary statistics (total files, total size, collections)
11. System prints message "DRY RUN - No files were modified"
12. System exits with status code 0 (success) without writing any files

**Alternative Flows**:
- **2a. Not a Git Repository**: Display error and exit with code 1
- **6a. Invalid Collection ID**: Display error "Collection not found: {id}" and exit with code 1
- **7a. Network Failure**: Display error "Failed to fetch metadata" and exit with code 1
- **7b. Authentication Failure**: Display error "GitHub token required" and exit with code 1
- **9a. No Collections Selected**: Display message "No collections selected, nothing to preview" and exit with code 0

**Postconditions**: 
- No files written to filesystem (`.olaf` directory unchanged)
- User has detailed preview of installation plan
- User can make informed decision to proceed with actual installation
- Exit code 0 indicates preview was successful

**CLI Command**: `olaf install --dry-run`

**Command Example**:
```bash
# Dry-run with interactive selection
olaf install --dry-run

# Dry-run with specific collections
olaf install --select core,git-workflow --dry-run --non-interactive

# Dry-run with verbose output
olaf install --select core --dry-run --verbose

# Dry-run with custom registry
olaf install --registry-repo https://github.com/MyOrg/my-registry --dry-run
```

**Output Example**:
```
Loading OLAF registry...
Validating collection IDs: core, git-workflow

DRY RUN - Installation Preview:

Collection: core (Core OLAF Framework)
 Competencies:
 - base (3 files, 12.5 KB)
 → .olaf/competencies/base/main.yaml
 → .olaf/competencies/base/config.json
 → .olaf/competencies/base/README.md
 - logging (2 files, 8.2 KB)
 → .olaf/competencies/logging/logger.yaml
 → .olaf/competencies/logging/config.json

Collection: git-workflow (Git Workflow Automation)
 Competencies:
 - git-ops (4 files, 18.7 KB)
 → .olaf/competencies/git-ops/workflow.yaml
 → .olaf/competencies/git-ops/hooks.yaml
 → .olaf/competencies/git-ops/config.json
 → .olaf/competencies/git-ops/README.md

Summary:
 Total Collections: 2
 Total Competencies: 3
 Total Files: 9
 Total Size: 39.4 KB
 Existing Files to Overwrite: 0

DRY RUN - No files were modified
To proceed with installation, run: olaf install --select core,git-workflow --non-interactive
```

**Business Rules**:
- Dry-run mode MUST NOT write any files to filesystem
- Dry-run mode MUST NOT modify `.olaf` directory or any repository files
- System must fetch actual metadata from registry (not mock data)
- Preview must show exact file paths that would be created
- Preview must indicate which existing files would be overwritten
- Exit code 0 indicates successful preview (not successful installation)
- Dry-run can be combined with any other flags (`--select`, `--non-interactive`, `--verbose`)
- Network connectivity required (dry-run fetches real metadata)
- Authentication required for private registries (same as normal install)

**Source Evidence:**
- **VSCode: [README.md:46-52](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L46)**
- **GitHub: [README.md:46-52](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L46-L52)**

---

## Use Case 4: Multi-Repository Installation

**Description**: Install OLAF framework across multiple Git repositories under the current directory tree in a single operation. This use case enables bulk installation for monorepos, multi-project workspaces, or organizational-wide OLAF deployment. The system discovers all Git repositories recursively and installs selected collections to each repository.

**Actors**: 
- DevOps Engineer / System Administrator (managing multiple repos)
- OLAF CLI System
- GitHub Registry
- Multiple Git Repositories (installation targets)

**Preconditions**: 
- User is in a directory containing multiple Git repositories (directly or in subdirectories)
- Git is installed and accessible
- Network connectivity to GitHub (or configured registry)
- Optional: GitHub token for private repositories
- `--multi` flag provided
- Each target repository must be a valid Git repository

### User Journey Diagram

```mermaid
journey
 title Multi-Repository Installation Journey
 section Discovery
 Navigate to workspace: 5: DevOps
 Run multi install: 5: DevOps
 System scans tree: 4: System
 Display found repos: 5: System
 section Selection
 Review repo list: 4: DevOps
 Select collections: 5: DevOps
 Confirm targets: 4: DevOps
 section Installation
 Install to repo 1: 4: System
 Install to repo 2: 4: System
 Install to repo N: 4: System
 section Completion
 Display summary: 5: System
 Verify all repos: 5: DevOps
    %% Source: Architecture derived from repository structure analysis
```

### Workflow Diagram

```mermaid
flowchart TD
 Start([DevOps runs 'olaf install --multi']) --> ScanTree[Scan directory tree for Git repos]
 ScanTree --> CountRepos{Repos Found?}
 CountRepos -->|0| ErrorNoRepos[Error: No Git repositories found]
 CountRepos -->|1| SingleRepo[Single repo - proceed normally]
 CountRepos -->|Multiple| Interactive{Interactive Mode?}
 Interactive -->|Yes| DisplayRepos[Display list of found repositories]
 Interactive -->|No| AutoProceed[Auto-proceed with all repos]
 DisplayRepos --> UserConfirm{User Confirms?}
 UserConfirm -->|No| Cancel[Cancel installation]
 UserConfirm -->|Yes| SelectCollections[Select collections to install]
 AutoProceed --> SelectCollections
 SelectCollections --> ValidateCollections{Valid Collections?}
 ValidateCollections -->|No| ErrorInvalidID[Error: Invalid collection ID]
 ValidateCollections -->|Yes| LoopRepos[For each repository]
 LoopRepos --> SetContext[Set current repo context]
 SetContext --> InstallToRepo[Install collections to repo]
 InstallToRepo --> RepoSuccess{Success?}
 RepoSuccess -->|No| LogError[Log error for this repo]
 RepoSuccess -->|Yes| LogSuccess[Log success for this repo]
 LogError --> NextRepo{More Repos?}
 LogSuccess --> NextRepo
 NextRepo -->|Yes| LoopRepos
 NextRepo -->|No| DisplaySummary[Display installation summary]
 DisplaySummary --> CheckFailures{Any Failures?}
 CheckFailures -->|Yes| ExitPartial[Exit code 1 - partial success]
 CheckFailures -->|No| ExitSuccess[Exit code 0 - all success]
 SingleRepo --> End([Complete])
 Cancel --> End
 ErrorNoRepos --> End
 ErrorInvalidID --> End
 ExitPartial --> End
 ExitSuccess --> End
    %% Source: Architecture derived from repository structure analysis
```

**Main Flow**:
1. DevOps engineer navigates to workspace root directory (containing multiple repos)
2. Engineer executes `olaf install --multi` command
3. System recursively scans current directory tree for Git repositories (`.git` directories)
4. System builds list of discovered repository paths
5. If multiple repositories found and interactive mode: System displays list of repositories
6. If interactive mode: User confirms which repositories to target (or all)
7. System prompts for collection selection (interactive) or uses `--select` flag (non-interactive)
8. System validates selected collection IDs exist in registry
9. System fetches collection metadata and competency files from registry (once, shared across repos)
10. System iterates through each target repository:
 - Changes context to repository directory
 - Creates `.olaf` directory structure if not exists
 - Writes competency files to `.olaf` subdirectories
 - Logs success or failure for this repository
11. System displays summary of installation results:
 - Total repositories processed
 - Successful installations count
 - Failed installations count (with error details)
12. System exits with code 0 if all succeeded, code 1 if any failed

**Alternative Flows**:
- **3a. No Git Repositories Found**: Display error "No Git repositories found in directory tree" and exit with code 1
- **3b. Single Repository Found**: Proceed with normal single-repo installation (Use Case 1 or 2)
- **6a. User Cancels**: Display "Installation cancelled" and exit with code 0
- **8a. Invalid Collection ID**: Display error and exit with code 1 (before processing any repos)
- **9a. Network Failure**: Display error "Failed to fetch collections" and exit with code 1
- **10a. Repository Write Failure**: Log error for specific repository, continue with remaining repositories
- **10b. Repository Not Writable**: Log warning "Skipping {repo}: permission denied", continue with remaining repositories

**Postconditions**: 
- `.olaf` directory exists in each successfully processed repository
- Selected competencies installed to all target repositories (or logged failures)
- Summary report shows success/failure status for each repository
- Exit code indicates overall success (0) or partial failure (1)

**CLI Command**: `olaf install --multi`

**Command Example**:
```bash
# Interactive multi-repo installation
olaf install --multi

# Non-interactive multi-repo with specific collections
olaf install --multi --select core,git-workflow --non-interactive

# Multi-repo with verbose logging
olaf install --multi --select core --verbose

# Multi-repo with custom registry
olaf install --multi --registry-repo https://github.com/MyOrg/my-registry --branch main
```

**Output Example**:
```
Scanning directory tree for Git repositories...
Found 4 repositories:
 1. /workspace/project-a
 2. /workspace/project-b
 3. /workspace/tools/helper-lib
 4. /workspace/tools/cli-tool

Proceed with installation to all 4 repositories? (y/n): y

Select collections (comma-separated IDs): core,git-workflow

Installing to 4 repositories...

[1/4] Installing to /workspace/project-a
 ✓ Installed 6 competencies

[2/4] Installing to /workspace/project-b
 ✓ Installed 6 competencies

[3/4] Installing to /workspace/tools/helper-lib
 ✗ Error: Permission denied writing to .olaf directory

[4/4] Installing to /workspace/tools/cli-tool
 ✓ Installed 6 competencies

Installation Summary:
 Total Repositories: 4
 Successful: 3
 Failed: 1
 
Failed Repositories:
 - /workspace/tools/helper-lib: Permission denied

Exit code: 1 (partial success)
```

**Business Rules**:
- System must scan recursively for all Git repositories under current directory
- Maximum scan depth: 10 levels (prevent infinite recursion)
- Exclude hidden directories (starting with `.`) except `.git` itself
- Each repository is processed independently (failure in one doesn't stop others)
- Collection metadata fetched once and reused for all repositories (efficiency)
- Interactive mode prompts for repository confirmation if multiple repos found
- Non-interactive mode processes all found repositories automatically
- Exit code 0 only if ALL repositories succeed, code 1 if ANY fail
- Detailed error logging required for each failed repository
- Summary report required showing per-repository status

**Source Evidence:**
- **VSCode: [README.md:28-29](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L28)**
- **GitHub: [README.md:28-29](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L28-L29)**

---

## Use Case 5: Custom Registry Configuration

**Description**: Configure OLAF to use a custom Git repository as the primary registry source instead of the default OSS GitHub repository. This use case enables organizations to maintain private OLAF registries with proprietary competencies, internal skills, and custom collections while optionally falling back to the public OSS registry.

**Actors**: 
- DevOps Engineer / System Administrator (configuring registry)
- OLAF CLI System
- Custom Registry Repository (private or public Git repo)
- OSS Registry (optional fallback)

**Preconditions**: 
- User has access to custom registry repository (public or private with token)
- Custom registry contains valid `collections.json` file
- Custom registry follows OLAF registry structure
- Git is installed and accessible
- Network connectivity to custom registry host
- Optional: GitHub token for private custom registry

### User Journey Diagram

```mermaid
journey
 title Custom Registry Configuration Journey
 section Setup
 Identify registry repo: 4: DevOps
 Prepare access token: 4: DevOps
 Configure olaf: 5: DevOps
 section Validation
 Test connectivity: 4: System
 Validate structure: 4: System
 Fetch collections: 5: System
 section Installation
 Run install command: 5: DevOps
 Use custom registry: 5: System
 Verify competencies: 5: DevOps
 section Fallback
 Primary fails: 2: System
 Try OSS fallback: 4: System
 Complete install: 5: System
    %% Source: Architecture derived from repository structure analysis
```

### Workflow Diagram

```mermaid
flowchart TD
 Start([DevOps runs 'olaf install --registry-repo URL --branch BRANCH']) --> ParseFlags[Parse registry flags]
 ParseFlags --> ValidateURL{Valid Git URL?}
 ValidateURL -->|No| ErrorURL[Error: Invalid repository URL]
 ValidateURL -->|Yes| CheckBranch{Branch Specified?}
 CheckBranch -->|No| ResolveBranch[Resolve default branch - main/master]
 CheckBranch -->|Yes| UseBranch[Use specified branch]
 ResolveBranch --> ConnectRegistry
 UseBranch --> ConnectRegistry[Connect to custom registry]
 ConnectRegistry --> AuthCheck{Private Repo?}
 AuthCheck -->|Yes| CheckToken{Token Available?}
 CheckToken -->|No| ErrorAuth[Error: GitHub token required]
 CheckToken -->|Yes| Authenticate[Authenticate with token]
 AuthCheck -->|No| Authenticate
 Authenticate --> FetchCollections[Fetch collections.json]
 FetchCollections --> ValidateStructure{Valid Structure?}
 ValidateStructure -->|No| CheckFallback{OSS Fallback Enabled?}
 ValidateStructure -->|Yes| UseCustom[Use custom registry collections]
 CheckFallback -->|No| ErrorStructure[Error: Invalid registry structure]
 CheckFallback -->|Yes| FallbackOSS[Fallback to OSS registry]
 FallbackOSS --> FetchOSS[Fetch from OSS GitHub]
 FetchOSS --> UseOSS[Use OSS collections]
 UseCustom --> ProceedInstall[Proceed with installation]
 UseOSS --> ProceedInstall
 ProceedInstall --> Success[Installation complete]
 Success --> End([Complete])
 ErrorURL --> End
 ErrorAuth --> End
 ErrorStructure --> End
    %% Source: Architecture derived from repository structure analysis
```

**Main Flow**:
1. DevOps engineer identifies custom registry repository URL
2. Engineer prepares authentication token if registry is private
3. Engineer executes `olaf install --registry-repo <url> --branch <branch>` command
4. System parses registry URL and validates format (Git URL)
5. System determines branch to use:
 - If `--branch` flag provided: use specified branch
 - If not provided: resolve default branch (main or master) via Git API
6. System attempts to connect to custom registry repository
7. If private repository: System checks for GitHub token (GITHUB_TOKEN/GH_TOKEN env var or `--token` flag)
8. System authenticates with custom registry using token
9. System fetches `collections.json` file from custom registry at specified branch
10. System validates registry structure:
 - `collections.json` exists and is valid JSON
 - Collections array contains valid collection objects
 - Each collection has required fields (id, name, competencies)
11. System uses custom registry collections for installation
12. System proceeds with normal installation flow (Use Case 1 or 2)
13. System fetches competency files from custom registry
14. System installs competencies to `.olaf` directory
15. System displays success message indicating custom registry was used

**Alternative Flows**:
- **4a. Invalid URL Format**: Display error "Invalid Git repository URL" and exit with code 1
- **6a. Network Failure**: Display error "Cannot connect to custom registry" and check fallback
- **7a. Missing Token for Private Repo**: Display error "GitHub token required for private repository" and exit with code 1
- **8a. Authentication Failure**: Display error "Invalid GitHub token" and exit with code 1
- **9a. Collections File Not Found**: Display error "Custom registry missing collections.json" and check fallback
- **10a. Invalid Registry Structure**: Display error "Invalid registry structure" and check fallback
- **Fallback Flow**: If custom registry fails and OSS fallback enabled (`--use-oss` or config):
 - System displays warning "Custom registry unavailable, falling back to OSS"
 - System connects to default OSS GitHub registry
 - System fetches collections from OSS registry
 - System proceeds with installation using OSS collections

**Postconditions**: 
- OLAF installation uses custom registry as primary source
- Competencies installed from custom registry (or OSS fallback)
- Registry configuration can be persisted in `olaf-config.json` for future use
- User can verify registry source in verbose output

**CLI Command**: `olaf install --registry-repo <url> --branch <branch>`

**Command Example**:
```bash
# Install with custom private registry
olaf install --registry-repo https://github.com/MyOrg/my-olaf-registry --branch main --token $GITHUB_TOKEN

# Install with custom public registry
olaf install --registry-repo https://github.com/PublicOrg/public-olaf-registry --branch develop

# Install with custom registry and specific collections
olaf install --registry-repo https://github.com/MyOrg/my-registry --branch main --select core,custom-skill --non-interactive

# Install with custom registry and OSS fallback
olaf install --registry-repo https://github.com/MyOrg/my-registry --use-oss

# Verbose output to verify registry source
olaf install --registry-repo https://github.com/MyOrg/my-registry --verbose
```

**Configuration File Example (olaf-config.json)**:
```json
{
 "registry": {
 "primary-repo": "https://github.com/MyOrg/my-olaf-registry",
 "branch": "main",
 "secondary-repos": [
 "https://github.com/MyOrg/secondary-registry"
 ],
 "use-oss": true
 },
 "seed": {
 "organization": "MyOrg",
 "repo": "my-olaf-registry",
 "branch": "main"
 }
}
```

**Output Example**:
```
Loading OLAF registry from custom source...
Registry: https://github.com/MyOrg/my-olaf-registry (branch: main)
Authenticating with GitHub token...
Fetching collections.json...
Found 8 collections in custom registry:

1. core - Core OLAF Framework
2. custom-skill - Organization-Specific Skills
3. security - Security Competencies
...

Select collections (comma-separated IDs): core,custom-skill

Installing collections from custom registry...
Fetching competencies from https://github.com/MyOrg/my-olaf-registry...
Writing files to .olaf/...
✓ Installed 8 competencies from custom registry
✓ Installation complete
```

**Business Rules**:
- Custom registry URL must be a valid Git repository URL (https or ssh format)
- Custom registry must contain `collections.json` at repository root
- `collections.json` must follow OLAF registry schema (collections array with id, name, competencies)
- If `--branch` not specified, system resolves default branch (main or master) via Git API
- Private registries require valid GitHub token (environment variable or `--token` flag)
- Token must have read access to custom registry repository
- OSS fallback is optional (controlled by `--use-oss` flag or config file)
- If fallback enabled and custom registry fails, system warns user and uses OSS
- If fallback disabled and custom registry fails, installation fails with error
- Registry configuration can be persisted in `olaf-config.json` for convenience
- Verbose mode (`--verbose`) displays registry source and connection details

**Source Evidence:**
- **VSCode: [README.md:20-23](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L20)**
- **GitHub: [README.md:20-23](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L20-L23)**
- **VSCode: [internal/model/model.go:8-17](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L8)**
- **GitHub: [internal/model/model.go:8-17](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/model/model.go#L8-L17)**
- **VSCode: [internal/model/model.go:19-23](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L19)**
- **GitHub: [internal/model/model.go:19-23](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/model/model.go#L19-L23)**

---

## CLI Commands Summary

| Command | Flags | Use Case | Description |
|---------|-------|----------|-------------|
| `olaf install` | None | UC1 | Interactive installation with default registry |
| `olaf install` | `--select <ids> --non-interactive` | UC2 | Non-interactive installation with specific collections |
| `olaf install` | `--dry-run` | UC3 | Preview installation without modifying files |
| `olaf install` | `--multi` | UC4 | Install across multiple repositories |
| `olaf install` | `--registry-repo <url> --branch <branch>` | UC5 | Install from custom registry |
| `olaf install` | `--verbose` | All | Enable verbose logging for debugging |
| `olaf install` | `--token <token>` | UC5 | Provide GitHub token for private registries |
| `olaf install` | `--use-oss` | UC5 | Enable OSS fallback for custom registry |
| `olaf install` | `--config <path>` | All | Specify custom config file path |
| `olaf install` | `--version` | N/A | Display OLAF CLI version |

**Source Evidence:**
- **VSCode: [README.md:11-52](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L11)**
- **GitHub: [README.md:11-52](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L11-L52)**

---

## Business Rules Summary

### Registry and Configuration Rules
- **Registry Structure**: All registries (default OSS or custom) must contain valid `collections.json` at repository root
- **Collections Schema**: Each collection must have `id`, `name`, `description`, and `competencies` array fields
- **Branch Resolution**: If `--branch` not specified, system resolves default branch (main or master) via Git API
- **Authentication**: Private registries require valid GitHub token via environment variable (GITHUB_TOKEN/GH_TOKEN) or `--token` flag
- **Fallback Behavior**: OSS fallback is optional (controlled by `--use-oss` flag or config file `use-oss` setting)
- **Config Persistence**: Registry configuration can be persisted in `olaf-config.json` for repeated use

### Installation Rules
- **Repository Validation**: Target directory must be a valid Git repository (contains `.git` directory)
- **Directory Structure**: System creates `.olaf` directory structure if not exists
- **File Overwriting**: Installation overwrites existing files in `.olaf` directory without merge or backup
- **Remote-Only Mode**: System uses remote-only mode by default (no local fallbacks unless `--allow-local` flag)
- **Atomic Installation**: Installation is atomic in multi-repo mode (either all succeed or failures logged)

### Interactive vs Non-Interactive Mode
- **Interactive Default**: Interactive mode is default behavior (no flag required)
- **Non-Interactive Requirements**: `--select` flag REQUIRED when `--non-interactive` flag present
- **Collection ID Format**: Collection IDs must be comma-separated without spaces (e.g., "core,git,docker")
- **Validation**: All specified collection IDs must exist in registry (fail-fast on first invalid ID)
- **User Prompts**: No user prompts or interactive menus allowed in non-interactive mode

### Multi-Repository Rules
- **Scan Depth**: Maximum scan depth of 10 levels to prevent infinite recursion
- **Directory Exclusion**: Exclude hidden directories (starting with `.`) except `.git` itself
- **Independent Processing**: Each repository processed independently (failure in one doesn't stop others)
- **Metadata Caching**: Collection metadata fetched once and reused for all repositories (efficiency)
- **Exit Codes**: Exit code 0 only if ALL repositories succeed, code 1 if ANY fail

### Dry-Run Rules
- **No File Modification**: Dry-run mode MUST NOT write any files to filesystem
- **Real Metadata**: System must fetch actual metadata from registry (not mock data)
- **Preview Accuracy**: Preview must show exact file paths that would be created
- **Overwrite Detection**: Preview must indicate which existing files would be overwritten
- **Exit Code Meaning**: Exit code 0 indicates successful preview (not successful installation)

### Error Handling and Logging
- **Exit Codes**: Exit code 0 for success, non-zero for any failure (CI/CD integration)
- **Verbose Logging**: Verbose mode (`--verbose`) recommended for CI/CD debugging
- **Error Details**: Detailed error logging required for each failed operation
- **Summary Reports**: Summary report required showing per-repository status in multi-repo mode

**Source Evidence:**
- **VSCode: [README.md:1-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L1)**
- **GitHub: [README.md:1-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L1-L100)**
- **VSCode: [internal/model/model.go:1-28](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L1)**
- **GitHub: [internal/model/model.go:1-28](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/model/model.go#L1-L28)**

---

## Data Models

### RepoRef (Repository Reference)
Represents a Git repository reference with connection details.

**Fields:**
- `URL` (string): Full Git repository URL (https or ssh format)
- `Owner` (string): Repository owner/organization name
- `Repo` (string): Repository name
- `Branch` (string): Resolved branch name (main/master or API default)

**Source:**
- **VSCode: [internal/model/model.go:3-7](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L3)**
- **GitHub: [internal/model/model.go:3-7](https://github.com/Amadeus-xDLC/genai.olaf/blob/master