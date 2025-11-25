# Use Cases Documentation

**Total Use Cases Documented**: 6

## Overview

This document describes the key functional use cases supported by the OLAF CLI Tool (Orchestrated Language-Aware Framework), a command-line application for managing OLAF installations across Git repositories. The tool enables discovery, installation, bundling, and distribution of OLAF competencies and skills across single or multiple repositories.

OLAF CLI provides both interactive and non-interactive modes for flexible automation and manual workflows. Each use case includes detailed steps, command examples, business rules, and expected outcomes to provide a comprehensive understanding of the system's capabilities.

**Key Capabilities**:
- Install OLAF framework with competencies and skills
- Multi-repository installation support
- Registry-based skill discovery
- Dry-run mode for safe previewing
- Interactive and non-interactive modes
- GitHub token authentication
- Local and remote installation modes

### OLAF Installation Lifecycle

The following state diagram shows the high-level lifecycle of an OLAF installation operation:

```mermaid
stateDiagram-v2
 [*] --> Initialized: olaf install command
 Initialized --> Discovering: Load configuration
 Discovering --> Selecting: Fetch collections
 Selecting --> Validating: User selects collections
 Validating --> Installing: Validation passed
 Validating --> Error: Validation failed
 Installing --> Completed: Installation successful
 Installing --> Error: Installation failed
 Completed --> [*]
 Error --> [*]
 
 note right of Discovering
 Registry lookup
 GitHub API calls
 OSS fallback
 end note
 
 note right of Installing
 File operations
 Git operations
 Cache updates
 end note
    %% Source: Architecture derived from repository structure analysis
```

**Source Evidence**:
- **VSCode**: [README.md:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L1)
- **GitHub**: [README.md:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L1-L50)

---

## Use Case 1: Interactive OLAF Installation

**Description**: Install OLAF competencies and skills into the current repository using an interactive selection interface. The system discovers available collections from configured registries, presents them to the user for selection, validates the choices, and installs the selected competencies.

**Actors**: 
- Developer/User (authenticated with GitHub token)
- OLAF CLI System
- GitHub Registry (primary and secondary repositories)
- OSS GitHub Repository (fallback)

**Preconditions**: 
- User is in a valid Git repository directory
- GitHub token is available (via GITHUB_TOKEN, GH_TOKEN environment variable, or --token flag)
- Network connectivity to GitHub API
- Valid olaf-config.json exists or can be created
- User has read permissions on registry repositories

### Workflow Diagram

```mermaid
flowchart TD
 Start([User runs: olaf install]) --> CheckRepo{Valid Git Repo?}
 CheckRepo -->|No| ErrorRepo[Error: Not a Git repository]
 CheckRepo -->|Yes| LoadConfig[Load olaf-config.json]
 LoadConfig --> CheckToken{GitHub Token?}
 CheckToken -->|No| ErrorToken[Error: No GitHub token]
 CheckToken -->|Yes| FetchCollections[Fetch collections from registry]
 FetchCollections --> CheckRegistry{Registry accessible?}
 CheckRegistry -->|No| TryOSS{OSS fallback enabled?}
 TryOSS -->|No| ErrorRegistry[Error: Cannot access registry]
 TryOSS -->|Yes| FetchOSS[Fetch from OSS repo]
 CheckRegistry -->|Yes| DisplayCollections[Display collections to user]
 FetchOSS --> DisplayCollections
 DisplayCollections --> UserSelect[User selects collections]
 UserSelect --> Validate{Valid selection?}
 Validate -->|No| ErrorValidation[Show validation errors]
 ErrorValidation --> UserSelect
 Validate -->|Yes| ConfirmInstall{User confirms?}
 ConfirmInstall -->|No| Cancel[Installation cancelled]
 ConfirmInstall -->|Yes| InstallFiles[Install competencies & skills]
 InstallFiles --> UpdateConfig[Update olaf-config.json]
 UpdateConfig --> Success[Display success message]
 Success --> End([Complete])
 Cancel --> End
 ErrorRepo --> End
 ErrorToken --> End
 ErrorRegistry --> End
 
 style Success fill:#1a4d1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorRepo fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorToken fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorRegistry fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorValidation fill:#4d4d1a,stroke:#333,stroke-width:2px,color:#fff
    %% Source: Architecture derived from repository structure analysis
```

### Sequence Diagram

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User
 participant CLI as OLAF CLI
 participant Config as Config Manager
 participant GitHub as GitHub API
 participant Registry as Registry Repo
 participant FileSystem as Local Files
 
 User->>CLI: olaf install
 CLI->>Config: Load olaf-config.json
 Config-->>CLI: Configuration loaded
 CLI->>GitHub: Authenticate with token
 GitHub-->>CLI: Authentication successful
 CLI->>Registry: GET /collections.json
 Registry-->>CLI: Collections list
 CLI->>User: Display collections (interactive)
 User->>CLI: Select collections [core, git-workflow]
 CLI->>CLI: Validate selections
 CLI->>User: Confirm installation?
 User->>CLI: Yes
 
 loop For each selected collection
 CLI->>Registry: GET /competencies/{id}
 Registry-->>CLI: Competency files
 CLI->>FileSystem: Write to .olaf/
 FileSystem-->>CLI: Files written
 end
 
 CLI->>Config: Update olaf-config.json
 Config-->>CLI: Config updated
 CLI->>User: Installation complete
    %% Source: Architecture derived from repository structure analysis
```

**Main Flow**:
1. User executes `olaf install` command in repository directory
2. System validates current directory is a Git repository
3. System loads or creates olaf-config.json configuration file
4. System retrieves GitHub token from environment (GITHUB_TOKEN/GH_TOKEN) or --token flag
5. System authenticates with GitHub API using token
6. System fetches collections.json from primary registry repository
7. If primary registry fails, system attempts OSS fallback repository (if use-oss enabled)
8. System parses collections and displays interactive selection menu
9. User selects one or more collections using interactive interface
10. System validates selected collection IDs exist in registry
11. System displays confirmation prompt with selected collections
12. User confirms installation
13. System downloads competencies and skills for selected collections
14. System writes files to .olaf/ directory structure
15. System updates olaf-config.json with installed collections metadata
16. System displays success message with installation summary

**Alternative Flows**:
- **2a. Not a Git Repository**: Display error "Not a valid Git repository" and exit with code 1
- **4a. No GitHub Token**: Display error "GitHub token required (set GITHUB_TOKEN or use --token)" and exit
- **6a. Registry Unreachable**: If use-oss enabled, fallback to OSS repository; otherwise error and exit
- **7a. OSS Fallback Fails**: Display error "Cannot access any registry" and exit
- **9a. User Cancels Selection**: Exit gracefully with message "Installation cancelled"
- **10a. Invalid Collection ID**: Display error "Collection ID not found: {id}" and re-prompt
- **12a. User Declines Confirmation**: Exit with message "Installation cancelled by user"
- **14a. File Write Error**: Display error "Failed to write files: {error}" and rollback changes
- **15a. Config Update Fails**: Display warning "Installation succeeded but config update failed"

**Postconditions**: 
- Selected competencies and skills installed in .olaf/ directory
- olaf-config.json updated with installation metadata
- User notified of successful installation
- System ready for skill usage

**Command**: `olaf install`

**Command Example**:
```bash
# Interactive installation (default mode)
olaf install

# With custom registry
olaf install --registry-repo https://github.com/MyOrg/my-olaf-registry --branch main

# With verbose logging
olaf install --verbose

# With custom config path
olaf install --config ./custom-olaf-config.json
```

**Expected Output Example**:
```
🔍 Discovering OLAF collections...
✓ Found 5 collections from registry

Select collections to install:
 [x] core - Core OLAF competencies
 [ ] git-workflow - Git workflow automation
 [ ] code-review - Code review helpers
 [ ] testing - Testing utilities
 [ ] docs - Documentation generators

Confirm installation of 1 collection(s)? (y/n): y

📦 Installing collections...
 ✓ core (3 competencies, 12 skills)

✅ Installation complete!
Updated: .olaf/core/...
Updated: olaf-config.json
```

**Business Rules**:
- GitHub token is mandatory for registry access
- Collections must exist in registry before installation
- Installation requires write permissions to current directory
- Duplicate installations overwrite existing files
- Config file must be valid JSON format
- Registry URL must be accessible GitHub repository
- OSS fallback only used if use-oss flag is true
- Interactive mode is default unless --non-interactive specified

**Source Evidence**:
- **VSCode**: [README.md:15-45](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L15)
- **GitHub**: [README.md:15-45](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L15-L45)
- **VSCode**: [internal/model/model.go:1-30](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L1)
- **GitHub**: [internal/model/model.go:1-30](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/model/model.go#L1-L30)

---

## Use Case 2: Non-Interactive OLAF Installation

**Description**: Install OLAF competencies and skills without user interaction, suitable for CI/CD pipelines and automated workflows. The system uses pre-specified collection IDs to perform installation without prompting the user.

**Actors**: 
- Automation Script/CI Pipeline
- OLAF CLI System
- GitHub Registry
- OSS GitHub Repository (fallback)

**Preconditions**: 
- Valid Git repository directory
- GitHub token available in environment or via flag
- Collection IDs known and specified via --select flag
- --non-interactive flag specified
- Network connectivity to GitHub API

### Workflow Diagram

```mermaid
flowchart TD
 Start([CI/CD runs: olaf install --select core,git --non-interactive]) --> ParseFlags[Parse command flags]
 ParseFlags --> ValidateFlags{Required flags present?}
 ValidateFlags -->|Missing --select| ErrorFlags[Error: --select required in non-interactive mode]
 ValidateFlags -->|OK| CheckRepo{Valid Git Repo?}
 CheckRepo -->|No| ErrorRepo[Error: Not a Git repository]
 CheckRepo -->|Yes| LoadConfig[Load olaf-config.json]
 LoadConfig --> CheckToken{GitHub Token?}
 CheckToken -->|No| ErrorToken[Error: No GitHub token]
 CheckToken -->|Yes| FetchCollections[Fetch collections from registry]
 FetchCollections --> ParseSelect[Parse --select IDs]
 ParseSelect --> ValidateIDs{All IDs valid?}
 ValidateIDs -->|No| ErrorIDs[Error: Invalid collection IDs]
 ValidateIDs -->|Yes| InstallFiles[Install selected collections]
 InstallFiles --> CheckSuccess{Installation successful?}
 CheckSuccess -->|No| ErrorInstall[Error: Installation failed]
 CheckSuccess -->|Yes| UpdateConfig[Update olaf-config.json]
 UpdateConfig --> Success[Exit code 0]
 Success --> End([Complete])
 ErrorFlags --> End
 ErrorRepo --> End
 ErrorToken --> End
 ErrorIDs --> End
 ErrorInstall --> End
 
 style Success fill:#1a4d1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorFlags fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorRepo fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorToken fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorIDs fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorInstall fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
    %% Source: Architecture derived from repository structure analysis
```

**Main Flow**:
1. CI/CD pipeline executes `olaf install --select core,git-workflow --non-interactive`
2. System parses command-line flags and validates required flags present
3. System validates --select flag contains comma-separated collection IDs
4. System validates current directory is a Git repository
5. System loads olaf-config.json configuration file
6. System retrieves GitHub token from environment or --token flag
7. System authenticates with GitHub API
8. System fetches collections.json from registry repository
9. System parses --select flag to extract collection IDs
10. System validates all specified collection IDs exist in registry
11. System downloads competencies and skills for specified collections (no user prompt)
12. System writes files to .olaf/ directory structure
13. System updates olaf-config.json with installation metadata
14. System exits with code 0 on success, non-zero on failure
15. System outputs structured logs for CI/CD parsing

**Alternative Flows**:
- **2a. Missing --select Flag**: Display error "--select required in non-interactive mode" and exit code 1
- **2b. Missing --non-interactive Flag**: System enters interactive mode (Use Case 1)
- **4a. Not a Git Repository**: Exit with code 1 and error message
- **6a. No GitHub Token**: Exit with code 1 and error "GitHub token required"
- **8a. Registry Unreachable**: Attempt OSS fallback; if fails, exit code 1
- **10a. Invalid Collection ID**: Exit with code 1 and error "Invalid collection ID: {id}"
- **11a. Download Fails**: Exit with code 1 and error "Failed to download collection: {id}"
- **12a. File Write Error**: Exit with code 1 and error "Failed to write files"
- **13a. Config Update Fails**: Exit with code 1 and error "Failed to update config"

**Postconditions**: 
- Specified collections installed in .olaf/ directory
- olaf-config.json updated with metadata
- Exit code 0 indicates success, non-zero indicates failure
- Structured logs available for CI/CD parsing

**Command**: `olaf install --select <ids> --non-interactive`

**Command Example**:
```bash
# Non-interactive installation with specific collections
olaf install --select core,git-workflow --non-interactive

# With custom registry and token
olaf install --select core --non-interactive \
 --registry-repo https://github.com/MyOrg/registry \
 --token $GITHUB_TOKEN

# In CI/CD pipeline with verbose logging
olaf install --select core,testing,docs --non-interactive --verbose
```

**Expected Output Example**:
```
INFO: Loading configuration from olaf-config.json
INFO: Authenticating with GitHub API
INFO: Fetching collections from registry
INFO: Validating collection IDs: [core, git-workflow]
INFO: Installing collection: core (3 competencies, 12 skills)
INFO: Installing collection: git-workflow (2 competencies, 8 skills)
INFO: Writing files to .olaf/
INFO: Updating olaf-config.json
SUCCESS: Installation complete (2 collections, 20 skills)
```

**Business Rules**:
- --select flag is mandatory in non-interactive mode
- Collection IDs must be comma-separated without spaces
- All specified collection IDs must exist in registry
- No user prompts or interactive elements allowed
- Exit code must be 0 for success, non-zero for any failure
- Logs must be structured for machine parsing
- Installation is atomic - all or nothing
- Failed installation must not leave partial state

**Source Evidence**:
- **VSCode**: [README.md:40-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L40)
- **GitHub**: [README.md:40-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L40-L50)

---

## Use Case 3: Dry-Run Installation Preview

**Description**: Preview OLAF installation changes without modifying local files. This use case allows users to validate their installation plan, verify collection contents, and ensure no conflicts before committing to actual installation.

**Actors**: 
- Developer/User
- OLAF CLI System
- GitHub Registry

**Preconditions**: 
- Valid Git repository directory
- GitHub token available
- --dry-run flag specified
- Network connectivity to GitHub API

### Workflow Diagram

```mermaid
flowchart TD
 Start([User runs: olaf install --dry-run]) --> LoadConfig[Load olaf-config.json]
 LoadConfig --> CheckToken{GitHub Token?}
 CheckToken -->|No| ErrorToken[Error: No GitHub token]
 CheckToken -->|Yes| FetchCollections[Fetch collections from registry]
 FetchCollections --> SelectMode{Interactive or --select?}
 SelectMode -->|Interactive| DisplayCollections[Display collections]
 SelectMode -->|--select| ParseSelect[Parse --select IDs]
 DisplayCollections --> UserSelect[User selects collections]
 UserSelect --> ValidateSelection{Valid?}
 ParseSelect --> ValidateSelection
 ValidateSelection -->|No| ErrorValidation[Show validation errors]
 ErrorValidation --> End([Exit])
 ValidateSelection -->|Yes| SimulateInstall[Simulate installation]
 SimulateInstall --> AnalyzeChanges[Analyze file changes]
 AnalyzeChanges --> CheckConflicts{Conflicts detected?}
 CheckConflicts -->|Yes| ShowConflicts[Display conflicts in yellow]
 CheckConflicts -->|No| ShowPlan[Display installation plan]
 ShowConflicts --> ShowPlan
 ShowPlan --> DisplaySummary[Display summary statistics]
 DisplaySummary --> Success[Exit with code 0 - NO FILES MODIFIED]
 Success --> End
 ErrorToken --> End
 
 style Success fill:#1a4d1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorToken fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorValidation fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ShowConflicts fill:#4d4d1a,stroke:#333,stroke-width:2px,color:#fff
    %% Source: Architecture derived from repository structure analysis
```

**Main Flow**:
1. User executes `olaf install --dry-run` with optional --select flag
2. System loads olaf-config.json configuration
3. System authenticates with GitHub API using token
4. System fetches collections from registry repository
5. System presents collections for selection (interactive or via --select)
6. User selects collections to preview
7. System validates selected collection IDs
8. System simulates installation process without writing files
9. System analyzes what files would be created, modified, or overwritten
10. System detects potential conflicts with existing files
11. System generates installation plan with file operations
12. System displays plan with color-coded operations (green=new, yellow=overwrite, red=conflict)
13. System displays summary statistics (files, competencies, skills)
14. System displays message "DRY RUN - No files were modified"
15. System exits with code 0

**Alternative Flows**:
- **3a. No GitHub Token**: Display error and exit with code 1
- **4a. Registry Unreachable**: Display error and exit with code 1
- **7a. Invalid Collection ID**: Display error and exit with code 1
- **10a. Critical Conflicts Detected**: Display conflicts in red and recommend resolution
- **11a. No Changes Needed**: Display "All selected collections already installed"

**Postconditions**: 
- No files modified on local filesystem
- User informed of planned changes
- Conflicts identified and displayed
- User can make informed decision about actual installation

**Command**: `olaf install --dry-run`

**Command Example**:
```bash
# Dry-run with interactive selection
olaf install --dry-run

# Dry-run with specific collections
olaf install --select core,git-workflow --dry-run --non-interactive

# Dry-run with verbose output
olaf install --dry-run --verbose
```

**Expected Output Example**:
```
🔍 DRY RUN MODE - No files will be modified

📦 Installation Plan:

Collection: core
 ✓ .olaf/core/competencies/code-analysis.md (NEW)
 ✓ .olaf/core/competencies/documentation.md (NEW)
 ⚠ .olaf/core/skills/analyze.sh (OVERWRITE - file exists)
 ✓ .olaf/core/skills/document.sh (NEW)

Collection: git-workflow
 ✓ .olaf/git-workflow/competencies/commit.md (NEW)
 ⚠ .olaf/git-workflow/skills/commit-msg.sh (OVERWRITE - file exists)

📊 Summary:
 Collections: 2
 Competencies: 3
 Skills: 4
 New files: 4
 Overwrites: 2
 Conflicts: 0

⚠ DRY RUN - No files were modified
To proceed with installation, run without --dry-run flag
```

**Business Rules**:
- --dry-run flag prevents all file system modifications
- System must simulate complete installation process
- All validation rules apply as in normal installation
- Conflicts must be clearly identified and color-coded
- Summary statistics must be accurate
- Exit code 0 indicates successful dry-run (not installation)
- User must be clearly informed no changes were made
- Dry-run can be combined with --select and --non-interactive

**Source Evidence**:
- **VSCode**: [README.md:48-52](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L48)
- **GitHub**: [README.md:48-52](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L48-L52)

---

## Use Case 4: Multi-Repository Installation

**Description**: Install OLAF competencies and skills across multiple Git repositories under the current directory tree. This use case enables bulk installation for monorepo structures or multi-project workspaces, with interactive or automated selection of target repositories.

**Actors**: 
- Developer/DevOps Engineer
- OLAF CLI System
- GitHub Registry
- Multiple Git Repositories

**Preconditions**: 
- Current directory contains multiple Git repositories (subdirectories)
- GitHub token available
- --multi flag specified
- User has write permissions to all target repositories
- Network connectivity to GitHub API

### Workflow Diagram

```mermaid
flowchart TD
 Start([User runs: olaf install --multi]) --> ScanTree[Scan directory tree for Git repos]
 ScanTree --> CountRepos{Repos found?}
 CountRepos -->|0| ErrorNoRepos[Error: No Git repositories found]
 CountRepos -->|1| SingleRepo[Run single-repo installation]
 CountRepos -->|Multiple| CheckInteractive{Interactive mode?}
 CheckInteractive -->|Yes| DisplayRepos[Display found repositories]
 CheckInteractive -->|No --select-repos| ParseRepos[Parse --select-repos flag]
 DisplayRepos --> UserSelectRepos[User selects target repos]
 UserSelectRepos --> ValidateRepos{Valid selection?}
 ParseRepos --> ValidateRepos
 ValidateRepos -->|No| ErrorValidation[Show validation errors]
 ValidateRepos -->|Yes| FetchCollections[Fetch collections from registry]
 FetchCollections --> SelectCollections[Select collections to install]
 SelectCollections --> ConfirmPlan{User confirms?}
 ConfirmPlan -->|No| Cancel[Installation cancelled]
 ConfirmPlan -->|Yes| LoopRepos[For each selected repository]
 LoopRepos --> InstallRepo[Install collections in repo]
 InstallRepo --> CheckRepoSuccess{Success?}
 CheckRepoSuccess -->|No| LogError[Log error, continue]
 CheckRepoSuccess -->|Yes| LogSuccess[Log success]
 LogError --> NextRepo{More repos?}
 LogSuccess --> NextRepo
 NextRepo -->|Yes| LoopRepos
 NextRepo -->|No| DisplaySummary[Display installation summary]
 DisplaySummary --> Success[Complete with summary]
 Success --> End([Exit])
 Cancel --> End
 ErrorNoRepos --> End
 ErrorValidation --> End
 SingleRepo --> End
 
 style Success fill:#1a4d1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorNoRepos fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorValidation fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style LogError fill:#4d4d1a,stroke:#333,stroke-width:2px,color:#fff
    %% Source: Architecture derived from repository structure analysis
```

### Multi-Repository Installation Sequence

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User
 participant CLI as OLAF CLI
 participant Scanner as Repo Scanner
 participant Registry as GitHub Registry
 participant Repo1 as Repository 1
 participant Repo2 as Repository 2
 participant RepoN as Repository N
 
 User->>CLI: olaf install --multi
 CLI->>Scanner: Scan directory tree
 Scanner->>Scanner: Find all .git directories
 Scanner-->>CLI: List of repositories [repo1, repo2, repoN]
 CLI->>User: Display found repositories
 User->>CLI: Select repositories [repo1, repo2]
 CLI->>Registry: Fetch collections
 Registry-->>CLI: Collections list
 CLI->>User: Select collections
 User->>CLI: Select [core, git-workflow]
 CLI->>User: Confirm installation plan?
 User->>CLI: Confirm
 
 loop For each selected repository
 CLI->>Repo1: cd repo1
 CLI->>Repo1: Install collections
 Repo1-->>CLI: Success
 CLI->>Repo2: cd repo2
 CLI->>Repo2: Install collections
 Repo2-->>CLI: Success
 end
 
 CLI->>User: Installation summary (2/2 succeeded)
    %% Source: Architecture derived from repository structure analysis
```

**Main Flow**:
1. User executes `olaf install --multi` in parent directory
2. System scans current directory tree for Git repositories (.git directories)
3. System identifies all Git repositories under current path
4. If multiple repositories found, system enters multi-repo mode
5. System displays list of found repositories with paths
6. User selects target repositories for installation (interactive or via --select-repos)
7. System validates selected repositories are accessible
8. System fetches collections from registry
9. User selects collections to install (same as single-repo flow)
10. System displays installation plan: X collections to Y repositories
11. User confirms installation plan
12. System iterates through each selected repository
13. For each repository: change directory, run installation, log result
14. System continues on error (logs failure, proceeds to next repo)
15. System displays summary: X/Y repositories succeeded, Z failed
16. System exits with code 0 if all succeeded, non-zero if any failed

**Alternative Flows**:
- **3a. No Git Repositories Found**: Display error "No Git repositories found under current directory" and exit
- **3b. Single Repository Found**: Automatically run single-repository installation (Use Case 1)
- **7a. Repository Inaccessible**: Display warning, skip repository, continue with others
- **11a. User Declines Plan**: Exit with message "Installation cancelled"
- **13a. Installation Fails in Repo**: Log error with repository name, continue to next repository
- **13b. Permission Denied**: Log error "Permission denied for repository: {path}", continue
- **15a. All Installations Failed**: Display error summary and exit with code 1

**Postconditions**: 
- Selected collections installed in all successful repositories
- Each repository has updated olaf-config.json
- Summary report shows success/failure per repository
- Failed repositories logged with error details
- User can retry failed repositories individually

**Command**: `olaf install --multi`

**Command Example**:
```bash
# Interactive multi-repo installation
olaf install --multi

# Non-interactive with specific repos and collections
olaf install --multi --select-repos repo1,repo2 --select core,git-workflow --non-interactive

# Dry-run across multiple repos
olaf install --multi --dry-run

# With verbose logging
olaf install --multi --verbose
```

**Expected Output Example**:
```
🔍 Scanning for Git repositories...
✓ Found 3 repositories:
 1. ./backend
 2. ./frontend
 3. ./shared-lib

Select repositories to install OLAF:
 [x] ./backend
 [x] ./frontend
 [ ] ./shared-lib

Select collections:
 [x] core
 [x] git-workflow

📦 Installation Plan:
 Repositories: 2 (backend, frontend)
 Collections: 2 (core, git-workflow)

Confirm installation? (y/n): y

Installing in ./backend...
 ✓ core installed (3 competencies, 12 skills)
 ✓ git-workflow installed (2 competencies, 8 skills)

Installing in ./frontend...
 ✓ core installed (3 competencies, 12 skills)
 ✓ git-workflow installed (2 competencies, 8 skills)

✅ Installation Summary:
 Succeeded: 2/2 repositories
 Failed: 0/2 repositories
 Total skills installed: 40
```

**Business Rules**:
- --multi flag enables multi-repository mode
- System scans recursively for .git directories
- Single repository found triggers single-repo mode automatically
- Installation continues on individual repository failures
- Each repository installation is independent
- Failed repositories do not block others
- Summary must show per-repository results
- Exit code 0 only if all repositories succeeded
- User can select subset of found repositories
- Same collections installed in all selected repositories

**Source Evidence**:
- **VSCode**: [README.md:35-38](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L35)
- **GitHub**: [README.md:35-38](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L35-L38)

---

## Use Case 5: Custom Registry Configuration

**Description**: Configure OLAF to use a custom registry repository instead of the default registry. This use case enables organizations to host their own private OLAF competency registries, supporting enterprise deployment scenarios with custom skills and internal competencies.

**Actors**: 
- DevOps Engineer/System Administrator
- OLAF CLI System
- Custom GitHub Registry Repository
- OSS GitHub Repository (fallback)

**Preconditions**: 
- Valid Git repository directory
- Custom registry repository exists and is accessible
- User has read permissions on custom registry
- GitHub token with appropriate permissions
- Custom registry follows OLAF registry structure (collections.json, competencies/)

### Workflow Diagram

```mermaid
flowchart TD
 Start([User runs: olaf install --registry-repo URL --branch main]) --> ParseFlags[Parse registry flags]
 ParseFlags --> ValidateURL{Valid GitHub URL?}
 ValidateURL -->|No| ErrorURL[Error: Invalid repository URL]
 ValidateURL -->|Yes| CheckBranch{Branch specified?}
 CheckBranch -->|No| DetectBranch[Detect default branch via API]
 CheckBranch -->|Yes| UseBranch[Use specified branch]
 DetectBranch --> TestAccess{Registry accessible?}
 UseBranch --> TestAccess
 TestAccess -->|No| TryOSS{OSS fallback enabled?}
 TryOSS -->|No| ErrorAccess[Error: Cannot access registry]
 TryOSS -->|Yes| UseOSS[Use OSS registry]
 TestAccess -->|Yes| FetchCollections[Fetch collections.json]
 UseOSS --> FetchCollections
 FetchCollections --> ValidateStructure{Valid registry structure?}
 ValidateStructure -->|No| ErrorStructure[Error: Invalid registry format]
 ValidateStructure -->|Yes| SaveConfig[Save registry config to olaf-config.json]
 SaveConfig --> ProceedInstall[Proceed with installation]
 ProceedInstall --> Success[Installation with custom registry]
 Success --> End([Complete])
 ErrorURL --> End
 ErrorAccess --> End
 ErrorStructure --> End
 
 style Success fill:#1a4d1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorURL fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorAccess fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorStructure fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style UseOSS fill:#4d4d1a,stroke:#333,stroke-width:2px,color:#fff
    %% Source: Architecture derived from repository structure analysis
```

**Main Flow**:
1. User executes `olaf install --registry-repo https://github.com/MyOrg/my-olaf-registry --branch main`
2. System parses --registry-repo flag and extracts GitHub URL
3. System validates URL format matches GitHub repository pattern
4. System extracts owner and repo name from URL
5. If --branch specified, use that branch; otherwise detect default branch via GitHub API
6. System authenticates with GitHub API using token
7. System tests access to custom registry repository
8. System fetches collections.json from custom registry
9. System validates registry structure (collections.json format, required fields)
10. System saves custom registry configuration to olaf-config.json
11. System proceeds with normal installation flow using custom registry
12. System displays message "Using custom registry: {URL}"
13. System fetches competencies from custom registry
14. System installs selected collections from custom registry
15. System updates olaf-config.json with registry metadata

**Alternative Flows**:
- **3a. Invalid URL Format**: Display error "Invalid GitHub repository URL" and exit
- **5a. Branch Not Found**: Display error "Branch '{branch}' not found in repository" and exit
- **7a. Access Denied**: If use-oss enabled, fallback to OSS registry; otherwise error and exit
- **9a. Invalid Registry Structure**: Display error "Registry does not contain valid collections.json" and exit
- **9b. Missing Required Fields**: Display error "collections.json missing required fields: {fields}" and exit
- **13a. Competency Not Found**: Display error "Competency '{id}' not found in custom registry" and exit

**Postconditions**: 
- olaf-config.json contains custom registry URL and branch
- Future installations use custom registry by default
- Collections fetched from custom registry
- OSS fallback available if configured

**Command**: `olaf install --registry-repo <url> --branch <name>`

**Command Example**:
```bash
# Install with custom registry
olaf install --registry-repo https://github.com/MyOrg/my-olaf-registry --branch main

# With specific collections
olaf install --registry-repo https://github.com/MyOrg/registry --branch develop \
 --select custom-core,internal-tools --non-interactive

# With OSS fallback enabled
olaf install --registry-repo https://github.com/MyOrg/registry \
 --use-oss --verbose
```

**olaf-config.json Example**:
```json
{
 "version": "0.0.2",
 "registry": {
 "primary-repo": "https://github.com/MyOrg/my-olaf-registry",
 "branch": "main",
 "secondary-repos": [],
 "use-oss": true
 },
 "installed": {
 "collections": ["custom-core", "internal-tools"],
 "last-updated": "2025-10-22T20:53:00Z"
 }
}
```

**Business Rules**:
- --registry-repo flag overrides default registry
- --branch flag requires --registry-repo to be specified
- Custom registry must follow OLAF registry structure
- collections.json must be at repository root
- Registry URL must be valid GitHub repository
- Branch must exist in repository
- User must have read access to registry
- Custom registry configuration persists in olaf-config.json
- OSS fallback can be enabled with use-oss flag
- Invalid registry structure causes installation failure

**Source Evidence**:
- **VSCode**: [README.md:25-28](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L25)
- **GitHub**: [README.md:25-28](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L25-L28)
- **VSCode**: [internal/model/model.go:8-13](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L8)
- **GitHub**: [internal/model/model.go:8-13](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/model/model.go#L8-L13)

---

## Use Case 6: List Available Skills

**Description**: Display all available OLAF skills and competencies in the current repository. This use case allows users to discover what OLAF capabilities are installed and available for use, including skill metadata, competency associations, and usage information.

**Actors**: 
- Developer/User
- OLAF CLI System
- Local .olaf/ Directory

**Preconditions**: 
- Valid Git repository directory
- OLAF installed in repository (.olaf/ directory exists)
- olaf-config.json exists with installation metadata

### Workflow Diagram

```mermaid
flowchart TD
 Start([User runs: olaf list]) --> CheckOlaf{.olaf/ exists?}
 CheckOlaf -->|No| ErrorNotInstalled[Error: OLAF not installed]
 CheckOlaf -->|Yes| LoadConfig[Load olaf-config.json]
 LoadConfig --> CheckConfig{Config valid?}
 CheckConfig -->|No| ErrorConfig[Error: Invalid config]
 CheckConfig -->|Yes| ScanDirectory[Scan .olaf/ directory structure]
 ScanDirectory --> ParseCompetencies[Parse competency files]
 ParseCompetencies --> ParseSkills[Parse skill files]
 ParseSkills --> BuildIndex[Build skills index]
 BuildIndex --> GroupByCollection[Group by collection]
 GroupByCollection --> FormatOutput[Format output table]
 FormatOutput --> DisplayTable[Display skills table]
 DisplayTable --> DisplaySummary[Display summary statistics]
 DisplaySummary --> Success[Exit code 0]
 Success --> End([Complete])
 ErrorNotInstalled --> End
 ErrorConfig --> End
 
 style Success fill:#1a4d1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorNotInstalled fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
 style ErrorConfig fill:#4d1a1a,stroke:#333,stroke-width:2px,color:#fff
    %% Source: Architecture derived from repository structure analysis
```

**Main Flow**:
1. User executes `olaf list` command in repository directory
2. System checks if .olaf/ directory exists
3. System loads olaf-config.json to get installation metadata
4. System validates config file format and required fields
5. System scans .olaf/ directory structure recursively
6. System identifies all competency files (.md files in competencies/ directories)
7. System identifies all skill files (.sh, .py, .js files in skills/ directories)
8. System parses competency metadata (name, description, collection)
9. System parses skill metadata (name, description, competency association)
10. System builds index of all skills grouped by collection and competency
11. System formats output as table with columns: Collection, Competency, Skill, Description
12. System displays table to user
13. System displays summary: X collections, Y competencies, Z skills
14. System exits with code 0

**Alternative Flows**:
- **2a. .olaf/ Not Found**: Display error "OLAF not installed in this repository. Run 'olaf install' first." and exit
- **3a. olaf-config.json Not Found**: Display warning "Config file not found, scanning directory only"
- **4a. Invalid Config Format**: Display warning "Invalid config file, using directory scan"
- **5a. Empty .olaf/ Directory**: Display message "No skills installed" and exit
- **9a. Parse Error**: Display warning "Could not parse file: {filename}", continue with others

**Postconditions**: 
- User informed of all installed skills
- Skills organized by collection and competency
- Summary statistics displayed
- No modifications to filesystem

**Command**: `olaf list`

**Command Example**:
```bash
# List all installed skills
olaf list

# List with verbose output (shows file paths)
olaf list --verbose

# List in JSON format (for scripting)
olaf list --json
```

**Expected Output Example**:
```
📋 Installed OLAF Skills

Collection: core
 Competency: code-analysis
 ✓ analyze-complexity - Analyze code complexity metrics
 ✓ detect-patterns - Detect code patterns and anti-patterns
 ✓ suggest-refactor - Suggest refactoring opportunities
 
 Competency: documentation
 ✓ generate-docs - Generate documentation from code
 ✓ update-readme - Update README with latest info
 ✓ create-diagrams - Create architecture diagrams

Collection: git-workflow
 Competency: commit-management
 ✓ commit-msg-validate - Validate commit message format
 ✓ commit-msg-generate - Generate commit message from changes
 
 Competency: branch-management
 ✓ branch-cleanup - Clean up merged branches
 ✓ branch-naming - Validate branch naming conventions

📊 Summary:
 Collections: 2
 Competencies: 4
 Skills: 10
 
Installation path: .olaf/
Config file: olaf-config.json
Last updated: 2025-10-22T20:53:00Z
```

**Business Rules**:
- Command requires OLAF to be installed (.olaf/ directory must exist)
- Skills are organized hierarchically: Collection → Competency → Skill
- Only executable skill files are listed (.sh, .py, .js extensions)
- Competency metadata comes from .md files
- Summary statistics must be accurate
- Command is read-only (no modifications)
- Invalid or unparseable files are skipped with warnings
- Output format can be table (default) or JSON (--json flag)

**Source Evidence**:
- **VSCode**: [README.md:1-10](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L1)
- **GitHub**: [README.md:1-10](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L1-L10)

---

## API Endpoints Summary

**Note**: OLAF CLI Tool is a command-line application and does not expose HTTP API endpoints. Instead, it interacts with GitHub API endpoints for registry access. The following table documents the GitHub API interactions:

| GitHub API Endpoint | Use Case | Description | Authentication |
|---------------------|----------|-------------|----------------|
| GET /repos/{owner}/{repo}/contents/collections.json | All Installation Use Cases | Fetch collections metadata from registry | GitHub Token (required) |
| GET /repos/{owner}/{repo}/contents/competencies/{id} | All Installation Use Cases | Fetch competency files from registry | GitHub Token (required) |
| GET /repos/{owner}/{repo}/contents/skills/{id} | All Installation Use Cases | Fetch skill files from registry | GitHub Token (required) |
| GET /repos/{owner}/{repo} | Custom Registry Configuration | Validate registry repository exists | GitHub Token (required) |
| GET /repos/{owner}/{repo}/branches/{branch} | Custom Registry Configuration | Validate branch exists in registry | GitHub Token (required) |
| GET /repos/{owner}/{repo}/git/trees/{sha} | Multi-Repository Installation | Recursively fetch directory structure | GitHub Token (required) |

**CLI Commands Summary**:

| Command | Flags | Use Case | Description |
|---------|-------|----------|-------------|
| olaf install | (none) | Interactive OLAF Installation | Interactive installation with collection selection |
| olaf install | --select, --non-interactive | Non-Interactive OLAF Installation | Automated installation for CI/CD |
| olaf install | --dry-run | Dry-Run Installation Preview | Preview changes without modifying files |
| olaf install | --multi | Multi-Repository Installation | Install across multiple repositories |
| olaf install | --registry-repo, --branch | Custom Registry Configuration | Use custom registry repository |
| olaf list | (none) | List Available Skills | Display installed skills and competencies |

**Source Evidence**:
- **VSCode**: [README.md:15-60](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L15)
- **GitHub**: [README.md:15-60](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L15-L60)

---

## Business Rules Summary

### Authentication & Authorization
- **GitHub Token Required**: All registry operations require valid GitHub token (GITHUB_TOKEN, GH_TOKEN, or --token flag)
- **Read Permissions**: User must have read access to registry repositories
- **Write Permissions**: User must have write access to target installation directories
- **Token Validation**: System validates token before attempting registry access

**Source Evidence**:
- **VSCode**: [README.md:30-32](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/README.md#L30)
- **GitHub**: [README.md:30-32](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/README.md#L30-L32)

### Registry Management
- **Primary Registry**: Default registry used for collection discovery
- **Secondary Registries**: Additional registries can be configured in olaf-config.json
- **OSS Fallback**: If use-oss enabled, system falls back to OSS GitHub repository when primary fails
- **Registry Structure**: Registry must contain collections.json at root with valid format
- **Branch Resolution**: System auto-detects default branch (main/master) if not specified
- **Custom Registries**: Organizations can host private registries with --registry-repo flag

**Source Evidence**:
- **VSCode**: [internal/model/model.go:8-13](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/internal/model/model.go#L8)
- **GitHub**: [internal/model/model.go:8-13](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/internal/model/model.go#L8-L13)

### Collection Management
- **Collection Structure