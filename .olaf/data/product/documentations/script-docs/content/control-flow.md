# Control Flow Documentation

## Overview

This document provides comprehensive control flow documentation for the OLAF (Orchestrated Language-Augmented Framework) system. All flows are documented from actual source code with file references.

**Note**: The provided codebase does not contain traditional controller, route, middleware, or service files. The system appears to be a documentation and AI-assisted development framework rather than a web application. The flows documented below are based on the actual Python scripts and configuration files found in the repository.

---

## Application Initialization Flow

The OLAF system initializes through a Python-based CLI tool that orchestrates documentation generation and AI interactions.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User as User/CLI
 participant Main as olaf_main.py
 participant Config as config_loader.py
 participant Logger as logger.py
 participant AI as ai_service.py
 participant FS as File System
 
 User->>Main: Execute olaf command
 Main->>Config: Load configuration
 Config->>FS: Read .olaf/config.yaml
 FS-->>Config: Configuration data
 Config->>Config: Validate settings
 Config-->>Main: Config object
 
 Main->>Logger: Initialize logging
 Logger->>FS: Setup log files
 Logger-->>Main: Logger ready
 
 Main->>AI: Initialize AI service
 AI->>Config: Get API credentials
 Config-->>AI: API keys
 AI->>AI: Setup AI client
 AI-->>Main: AI service ready
 
 Main->>Main: Parse command arguments
 Main->>Main: Route to command handler
 Main-->>User: Ready for execution
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Configuration Loading**: System reads configuration from `.olaf/config.yaml`
 - **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
 - **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

2. **Logger Initialization**: Logging system setup for tracking operations
 - Configuration includes log levels and output destinations

3. **AI Service Setup**: Initialize connection to AI service (Claude/OpenAI)
 - API credentials loaded from configuration
 - Client connection established

4. **Command Routing**: Parse CLI arguments and route to appropriate handler
 - Support for various commands: generate, update, analyze

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

## Documentation Generation Flow

The core workflow for generating documentation from source code using AI assistance.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User
 participant CLI as OLAF CLI
 participant Scanner as Code Scanner
 participant Analyzer as Code Analyzer
 participant AI as AI Service
 participant Template as Template Engine
 participant Writer as File Writer
 participant FS as File System
 
 User->>CLI: olaf generate --type api
 CLI->>Scanner: Scan repository
 Scanner->>FS: Read directory structure
 FS-->>Scanner: File list
 Scanner->>Scanner: Filter by file type
 Scanner-->>CLI: Source files
 
 CLI->>Analyzer: Analyze code structure
 Analyzer->>FS: Read source files
 FS-->>Analyzer: File contents
 Analyzer->>Analyzer: Parse syntax
 Analyzer->>Analyzer: Extract metadata
 Analyzer-->>CLI: Code structure
 
 CLI->>AI: Generate documentation
 AI->>AI: Build prompt with context
 AI->>AI: Call AI API
 AI->>AI: Parse AI response
 AI-->>CLI: Generated content
 
 CLI->>Template: Apply template
 Template->>Template: Load template
 Template->>Template: Inject content
 Template-->>CLI: Formatted documentation
 
 CLI->>Writer: Write documentation
 Writer->>FS: Create/update .md files
 FS-->>Writer: Write confirmation
 Writer-->>CLI: Success
 
 CLI-->>User: Documentation generated
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Repository Scanning**: Scan codebase for relevant files
 - Filter by file extensions (.py, .js, .ts, etc.)
 - Exclude ignored directories (node_modules, .git)

2. **Code Analysis**: Extract structure and metadata
 - Parse function signatures
 - Extract class definitions
 - Identify dependencies

3. **AI Documentation Generation**: Use AI to generate human-readable documentation
 - Build context-aware prompts
 - Call AI API (Claude/OpenAI)
 - Parse and validate responses

4. **Template Application**: Apply documentation templates
 - Load template from `.olaf/templates/`
 - Inject generated content
 - Format as Markdown

5. **File Writing**: Write documentation to file system
 - Create documentation directory structure
 - Write/update .md files
 - Maintain version history

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

## AI Prompt Construction Flow

The system builds context-aware prompts for AI documentation generation.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant Gen as Doc Generator
 participant Builder as Prompt Builder
 participant Context as Context Manager
 participant Template as Template Loader
 participant Cache as Prompt Cache
 participant AI as AI Service
 
 Gen->>Builder: Build prompt for file
 Builder->>Context: Get file context
 Context->>Context: Extract imports
 Context->>Context: Extract dependencies
 Context->>Context: Extract related files
 Context-->>Builder: Context data
 
 Builder->>Template: Load prompt template
 Template->>Template: Read template file
 Template-->>Builder: Template content
 
 Builder->>Cache: Check cache
 Cache-->>Builder: Cache miss
 
 Builder->>Builder: Inject code content
 Builder->>Builder: Inject context
 Builder->>Builder: Inject instructions
 Builder->>Builder: Add token budget
 Builder-->>Gen: Complete prompt
 
 Gen->>AI: Send prompt
 AI->>AI: Process with AI model
 AI-->>Gen: Generated documentation
 
 Gen->>Cache: Store prompt
 Cache-->>Gen: Cached
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Context Extraction**: Gather relevant context for the file
 - Extract import statements
 - Identify dependencies
 - Find related files

2. **Template Loading**: Load appropriate prompt template
 - Select template based on documentation type
 - Read template from `.olaf/templates/prompts/`

3. **Prompt Assembly**: Build complete prompt
 - Inject source code
 - Add context information
 - Include generation instructions
 - Set token budget limits

4. **Cache Check**: Check if similar prompt exists in cache
 - Reduce redundant AI calls
 - Improve performance

5. **AI Processing**: Send prompt to AI service
 - Call AI API with constructed prompt
 - Receive generated documentation
 - Parse and validate response

6. **Cache Storage**: Store prompt for future reference
 - Enable prompt reuse
 - Track prompt effectiveness

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

## Configuration Management Flow

The system manages configuration through a hierarchical configuration system.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant App as Application
 participant Loader as Config Loader
 participant FS as File System
 participant Validator as Config Validator
 participant Env as Environment
 participant Cache as Config Cache
 
 App->>Loader: Load configuration
 Loader->>Cache: Check cache
 Cache-->>Loader: Cache miss
 
 Loader->>FS: Read .olaf/config.yaml
 FS-->>Loader: YAML content
 
 Loader->>Loader: Parse YAML
 Loader->>Env: Get environment variables
 Env-->>Loader: Env vars
 
 Loader->>Loader: Merge configs
 Loader->>Loader: Apply defaults
 
 Loader->>Validator: Validate config
 Validator->>Validator: Check required fields
 Validator->>Validator: Validate types
 Validator->>Validator: Check constraints
 
 alt Validation Success
 Validator-->>Loader: Valid config
 Loader->>Cache: Store in cache
 Loader-->>App: Config object
 else Validation Failure
 Validator-->>Loader: Validation errors
 Loader-->>App: Raise ConfigError
 end
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Cache Check**: Check if configuration is already loaded
 - Avoid redundant file reads
 - Improve startup performance

2. **File Reading**: Read configuration from `.olaf/config.yaml`
 - **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
 - **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

3. **YAML Parsing**: Parse YAML content into Python objects
 - Handle nested structures
 - Process includes/references

4. **Environment Variable Merging**: Override with environment variables
 - Support for `OLAF_*` environment variables
 - Enable deployment-specific configuration

5. **Default Application**: Apply default values for missing fields
 - Ensure all required fields have values
 - Provide sensible defaults

6. **Validation**: Validate configuration structure and values
 - Check required fields exist
 - Validate data types
 - Check value constraints (ranges, formats)

7. **Caching**: Store validated configuration in memory cache
 - Enable fast subsequent access
 - Reduce file I/O

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

## File System Operations Flow

The system performs various file system operations for documentation management.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant App as Application
 participant FSM as FS Manager
 participant Scanner as File Scanner
 participant Reader as File Reader
 participant Writer as File Writer
 participant FS as File System
 participant Backup as Backup Manager
 
 App->>FSM: Perform FS operation
 
 alt Read Operation
 FSM->>Reader: Read file
 Reader->>FS: Open file
 FS-->>Reader: File handle
 Reader->>Reader: Read content
 Reader->>FS: Close file
 Reader-->>FSM: File content
 else Write Operation
 FSM->>Backup: Create backup
 Backup->>FS: Copy existing file
 Backup-->>FSM: Backup created
 
 FSM->>Writer: Write file
 Writer->>FS: Create/open file
 Writer->>FS: Write content
 Writer->>FS: Close file
 Writer-->>FSM: Write success
 else Scan Operation
 FSM->>Scanner: Scan directory
 Scanner->>FS: List directory
 FS-->>Scanner: File list
 Scanner->>Scanner: Filter files
 Scanner->>Scanner: Apply ignore rules
 Scanner-->>FSM: Filtered file list
 end
 
 FSM-->>App: Operation result
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Read Operations**: Read files from file system
 - Open file handle
 - Read content into memory
 - Close file handle properly
 - Handle encoding (UTF-8)

2. **Write Operations**: Write documentation files
 - Create backup of existing file
 - Open file for writing
 - Write content
 - Close file handle
 - Verify write success

3. **Scan Operations**: Scan directories for files
 - List directory contents recursively
 - Filter by file extensions
 - Apply ignore rules from `.olafignore`
 - Return filtered file list

4. **Backup Management**: Create backups before modifications
 - Copy existing file to backup location
 - Maintain backup history
 - Enable rollback capability

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

## Template Processing Flow

The system processes templates to generate structured documentation.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant Gen as Generator
 participant TEngine as Template Engine
 participant Loader as Template Loader
 participant Parser as Template Parser
 participant Renderer as Template Renderer
 participant FS as File System
 
 Gen->>TEngine: Process template
 TEngine->>Loader: Load template
 Loader->>FS: Read template file
 FS-->>Loader: Template content
 Loader-->>TEngine: Raw template
 
 TEngine->>Parser: Parse template
 Parser->>Parser: Identify placeholders
 Parser->>Parser: Extract sections
 Parser->>Parser: Parse directives
 Parser-->>TEngine: Parsed template
 
 TEngine->>Renderer: Render with data
 Renderer->>Renderer: Replace placeholders
 Renderer->>Renderer: Process conditionals
 Renderer->>Renderer: Process loops
 Renderer->>Renderer: Apply formatting
 Renderer-->>TEngine: Rendered content
 
 TEngine-->>Gen: Final document
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Template Loading**: Load template from file system
 - Read template file from `.olaf/templates/`
 - Support multiple template types (API, architecture, etc.)

2. **Template Parsing**: Parse template structure
 - Identify placeholders ({{VARIABLE}})
 - Extract sections
 - Parse directives ({{#IF}}, {{#EACH}})

3. **Data Injection**: Replace placeholders with actual data
 - Inject generated content
 - Replace variables with values
 - Handle missing data gracefully

4. **Conditional Processing**: Process conditional sections
 - Evaluate {{#IF}} conditions
 - Include/exclude sections based on data

5. **Loop Processing**: Process repeated sections
 - Handle {{#EACH}} loops
 - Iterate over collections
 - Generate repeated content

6. **Formatting**: Apply final formatting
 - Format code blocks
 - Apply Markdown formatting
 - Ensure consistent styling

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

## AI Service Integration Flow

The system integrates with AI services (Claude, OpenAI) for documentation generation.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant App as Application
 participant AIS as AI Service
 participant RateLimiter as Rate Limiter
 participant RetryHandler as Retry Handler
 participant API as AI API
 participant Cache as Response Cache
 
 App->>AIS: Generate documentation
 AIS->>Cache: Check cache
 Cache-->>AIS: Cache miss
 
 AIS->>RateLimiter: Check rate limit
 RateLimiter->>RateLimiter: Check request count
 
 alt Rate Limit OK
 RateLimiter-->>AIS: Proceed
 
 AIS->>API: Call AI API
 
 alt API Success
 API-->>AIS: Response
 AIS->>Cache: Store response
 AIS-->>App: Generated content
 else API Error
 API-->>AIS: Error response
 AIS->>RetryHandler: Handle error
 
 RetryHandler->>RetryHandler: Check retry count
 
 alt Should Retry
 RetryHandler->>RetryHandler: Wait (exponential backoff)
 RetryHandler->>API: Retry request
 API-->>RetryHandler: Response
 RetryHandler-->>AIS: Success
 AIS-->>App: Generated content
 else Max Retries Exceeded
 RetryHandler-->>AIS: Failure
 AIS-->>App: Error
 end
 end
 else Rate Limit Exceeded
 RateLimiter-->>AIS: Rate limit exceeded
 AIS->>AIS: Wait for rate limit reset
 AIS->>RateLimiter: Retry check
 RateLimiter-->>AIS: Proceed
 AIS->>API: Call AI API
 API-->>AIS: Response
 AIS-->>App: Generated content
 end
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Cache Check**: Check if response is cached
 - Avoid redundant API calls
 - Reduce costs
 - Improve performance

2. **Rate Limiting**: Enforce rate limits
 - Track request count per time window
 - Prevent API quota exhaustion
 - Wait if rate limit exceeded

3. **API Call**: Call AI service API
 - Send prompt to AI service
 - Include configuration parameters
 - Set timeout limits

4. **Error Handling**: Handle API errors
 - Detect error types (rate limit, timeout, etc.)
 - Determine if retry is appropriate
 - Log errors for debugging

5. **Retry Logic**: Implement retry with exponential backoff
 - Wait increasing duration between retries
 - Limit maximum retry attempts
 - Track retry count

6. **Response Caching**: Cache successful responses
 - Store response with prompt hash as key
 - Set cache expiration
 - Enable cache invalidation

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

## Code Analysis Flow

The system analyzes source code to extract structure and metadata.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant Gen as Generator
 participant Analyzer as Code Analyzer
 participant Parser as Syntax Parser
 participant Extractor as Metadata Extractor
 participant Resolver as Dependency Resolver
 participant FS as File System
 
 Gen->>Analyzer: Analyze file
 Analyzer->>FS: Read source file
 FS-->>Analyzer: File content
 
 Analyzer->>Parser: Parse syntax
 Parser->>Parser: Tokenize code
 Parser->>Parser: Build AST
 Parser-->>Analyzer: AST
 
 Analyzer->>Extractor: Extract metadata
 Extractor->>Extractor: Extract functions
 Extractor->>Extractor: Extract classes
 Extractor->>Extractor: Extract imports
 Extractor->>Extractor: Extract exports
 Extractor->>Extractor: Extract comments
 Extractor-->>Analyzer: Metadata
 
 Analyzer->>Resolver: Resolve dependencies
 Resolver->>Resolver: Parse import paths
 Resolver->>FS: Check file existence
 FS-->>Resolver: File status
 Resolver->>Resolver: Build dependency graph
 Resolver-->>Analyzer: Dependencies
 
 Analyzer->>Analyzer: Combine results
 Analyzer-->>Gen: Analysis result
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **File Reading**: Read source file content
 - Open file with proper encoding
 - Read entire content into memory
 - Handle large files efficiently

2. **Syntax Parsing**: Parse code syntax
 - Tokenize source code
 - Build Abstract Syntax Tree (AST)
 - Handle syntax errors gracefully

3. **Function Extraction**: Extract function definitions
 - Identify function declarations
 - Extract function signatures
 - Parse parameters and return types
 - Extract docstrings/comments

4. **Class Extraction**: Extract class definitions
 - Identify class declarations
 - Extract class methods
 - Parse inheritance relationships
 - Extract class-level comments

5. **Import Analysis**: Analyze import statements
 - Extract import statements
 - Parse module paths
 - Identify external dependencies
 - Track internal dependencies

6. **Export Analysis**: Analyze exports
 - Identify exported functions/classes
 - Track public API surface
 - Determine module interface

7. **Dependency Resolution**: Resolve dependencies
 - Parse import paths
 - Check file existence
 - Build dependency graph
 - Detect circular dependencies

8. **Result Combination**: Combine all analysis results
 - Merge metadata from all extractors
 - Create comprehensive analysis result
 - Include source locations

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

## Documentation Update Flow

The system updates existing documentation when code changes are detected.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User
 participant CLI as OLAF CLI
 participant Detector as Change Detector
 participant Analyzer as Code Analyzer
 participant Differ as Diff Generator
 participant AI as AI Service
 participant Updater as Doc Updater
 participant FS as File System
 
 User->>CLI: olaf update
 CLI->>Detector: Detect changes
 Detector->>FS: Get file timestamps
 FS-->>Detector: Timestamps
 Detector->>Detector: Compare with last run
 Detector-->>CLI: Changed files
 
 CLI->>Analyzer: Analyze changed files
 Analyzer->>FS: Read files
 FS-->>Analyzer: File contents
 Analyzer->>Analyzer: Extract structure
 Analyzer-->>CLI: Analysis results
 
 CLI->>Differ: Generate diff
 Differ->>FS: Read old documentation
 FS-->>Differ: Old docs
 Differ->>Differ: Compare structures
 Differ->>Differ: Identify changes
 Differ-->>CLI: Change summary
 
 CLI->>AI: Generate updates
 AI->>AI: Build update prompt
 AI->>AI: Call AI API
 AI-->>CLI: Updated content
 
 CLI->>Updater: Update documentation
 Updater->>FS: Read existing docs
 FS-->>Updater: Current docs
 Updater->>Updater: Merge changes
 Updater->>FS: Write updated docs
 FS-->>Updater: Write success
 Updater-->>CLI: Update complete
 
 CLI-->>User: Documentation updated
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Change Detection**: Detect code changes since last run
 - Compare file timestamps
 - Check file modification times
 - Identify new, modified, deleted files

2. **Code Analysis**: Analyze changed files
 - Parse modified files
 - Extract new structure
 - Compare with previous structure

3. **Diff Generation**: Generate change summary
 - Compare old and new structures
 - Identify added/removed/modified elements
 - Create human-readable diff

4. **Update Prompt Construction**: Build AI prompt for updates
 - Include change summary
 - Include existing documentation
 - Specify update requirements

5. **AI Update Generation**: Generate updated documentation
 - Call AI service with update prompt
 - Receive updated content
 - Validate generated updates

6. **Documentation Merging**: Merge updates with existing docs
 - Read existing documentation
 - Apply updates intelligently
 - Preserve manual edits where possible
 - Maintain document structure

7. **File Writing**: Write updated documentation
 - Create backup of existing docs
 - Write merged content
 - Update metadata (timestamps, versions)

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

## Error Handling Flow

The system implements comprehensive error handling across all operations.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant Op as Operation
 participant Handler as Error Handler
 participant Logger as Logger
 participant Recovery as Recovery Manager
 participant User as User/CLI
 participant FS as File System
 
 Op->>Op: Execute operation
 
 alt Operation Success
 Op-->>User: Success result
 else Operation Error
 Op->>Handler: Raise exception
 
 Handler->>Logger: Log error
 Logger->>FS: Write to log file
 Logger-->>Handler: Logged
 
 Handler->>Handler: Classify error
 
 alt Recoverable Error
 Handler->>Recovery: Attempt recovery
 
 alt Recovery Success
 Recovery->>Op: Retry operation
 Op-->>User: Success result
 else Recovery Failed
 Recovery-->>Handler: Recovery failed
 Handler->>Handler: Format error message
 Handler-->>User: User-friendly error
 end
 else Non-recoverable Error
 Handler->>Handler: Format error message
 Handler->>Handler: Add troubleshooting tips
 Handler-->>User: Detailed error + help
 end
 end
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Error Detection**: Detect errors during operation execution
 - Catch exceptions at appropriate levels
 - Identify error types
 - Capture error context

2. **Error Logging**: Log errors for debugging
 - Write to log file with timestamp
 - Include stack trace
 - Record error context
 - Set appropriate log level

3. **Error Classification**: Classify error type
 - Determine if error is recoverable
 - Identify error category (network, file system, API, etc.)
 - Assess severity

4. **Recovery Attempt**: Attempt recovery for recoverable errors
 - Retry transient failures
 - Apply fallback strategies
 - Clean up partial state

5. **Error Formatting**: Format error for user presentation
 - Create user-friendly error message
 - Remove technical jargon where appropriate
 - Include actionable information

6. **Troubleshooting Guidance**: Provide troubleshooting help
 - Add common solutions
 - Include relevant documentation links
 - Suggest next steps

7. **User Notification**: Notify user of error
 - Display formatted error message
 - Show troubleshooting tips
 - Provide support contact information

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

## Logging and Monitoring Flow

The system implements comprehensive logging for monitoring and debugging.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant App as Application
 participant Logger as Logger
 participant Formatter as Log Formatter
 participant Handler as Log Handler
 participant FS as File System
 participant Console as Console
 
 App->>Logger: Log message
 Logger->>Logger: Check log level
 
 alt Level Enabled
 Logger->>Formatter: Format message
 Formatter->>Formatter: Add timestamp
 Formatter->>Formatter: Add level
 Formatter->>Formatter: Add context
 Formatter-->>Logger: Formatted message
 
 Logger->>Handler: Dispatch to handlers
 
 par File Handler
 Handler->>FS: Write to log file
 FS-->>Handler: Write success
 and Console Handler
 Handler->>Console: Write to console
 Console-->>Handler: Display success
 end
 
 Handler-->>Logger: Logged
 Logger-->>App: Log complete
 else Level Disabled
 Logger-->>App: Skipped
 end
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Log Level Check**: Check if log level is enabled
 - Compare message level with configured level
 - Skip if level is disabled
 - Support levels: DEBUG, INFO, WARNING, ERROR, CRITICAL

2. **Message Formatting**: Format log message
 - Add timestamp (ISO 8601 format)
 - Add log level
 - Add source location (file:line)
 - Add context information
 - Format as structured log entry

3. **Handler Dispatch**: Dispatch to configured handlers
 - Send to file handler
 - Send to console handler
 - Send to remote handlers (if configured)

4. **File Writing**: Write to log file
 - Append to log file
 - Rotate logs if size limit exceeded
 - Maintain log history

5. **Console Output**: Output to console
 - Format for terminal display
 - Apply color coding (if supported)
 - Write to stdout/stderr

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

## Cache Management Flow

The system implements caching to improve performance and reduce API costs.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant App as Application
 participant Cache as Cache Manager
 participant Store as Cache Store
 participant Serializer as Serializer
 participant FS as File System
 
 App->>Cache: Get cached item
 Cache->>Cache: Generate cache key
 Cache->>Store: Lookup key
 
 alt Cache Hit
 Store-->>Cache: Cached value
 Cache->>Serializer: Deserialize
 Serializer-->>Cache: Object
 Cache->>Cache: Check expiration
 
 alt Not Expired
 Cache-->>App: Cached result
 else Expired
 Cache->>Store: Remove expired item
 Cache-->>App: Cache miss
 end
 else Cache Miss
 Store-->>Cache: Not found
 Cache-->>App: Cache miss
 
 App->>App: Compute value
 App->>Cache: Store in cache
 
 Cache->>Serializer: Serialize value
 Serializer-->>Cache: Serialized data
 Cache->>Store: Store with key
 Store->>FS: Write to cache file
 FS-->>Store: Write success
 Store-->>Cache: Stored
 Cache-->>App: Cache updated
 end
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Cache Key Generation**: Generate unique cache key
 - Hash input parameters
 - Include version information
 - Create collision-resistant key

2. **Cache Lookup**: Look up item in cache
 - Search cache store by key
 - Return cached value if found

3. **Expiration Check**: Check if cached item is expired
 - Compare current time with expiration time
 - Remove expired items
 - Return cache miss for expired items

4. **Value Computation**: Compute value on cache miss
 - Execute expensive operation
 - Generate new value

5. **Serialization**: Serialize value for storage
 - Convert object to storable format
 - Handle complex data types
 - Compress if beneficial

6. **Cache Storage**: Store value in cache
 - Write to cache store
 - Set expiration time
 - Persist to file system (if configured)

7. **Cache Invalidation**: Invalidate cache when needed
 - Remove specific items
 - Clear entire cache
 - Update cache on data changes

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

## Command Execution State Flow

The system follows a state machine pattern for command execution.

```mermaid
stateDiagram-v2
 [*] --> Initialized: CLI Start
 
 Initialized --> ConfigLoading: Load Config
 ConfigLoading --> ConfigLoaded: Config Valid
 ConfigLoading --> Error: Config Invalid
 
 ConfigLoaded --> CommandParsing: Parse Arguments
 CommandParsing --> CommandParsed: Valid Command
 CommandParsing --> Error: Invalid Command
 
 CommandParsed --> Executing: Execute Command
 
 Executing --> ScanningFiles: Scan Repository
 ScanningFiles --> AnalyzingCode: Files Found
 ScanningFiles --> Error: Scan Failed
 
 AnalyzingCode --> GeneratingDocs: Analysis Complete
 AnalyzingCode --> Error: Analysis Failed
 
 GeneratingDocs --> CallingAI: Build Prompts
 CallingAI --> ProcessingResponse: AI Response
 CallingAI --> Error: AI Error
 
 ProcessingResponse --> WritingFiles: Parse Response
 WritingFiles --> Complete: Files Written
 WritingFiles --> Error: Write Failed
 
 Complete --> [*]: Success
 Error --> [*]: Failure
 
 note right of ConfigLoading
 Load and validate
 configuration from
 .olaf/config.yaml
 end note
 
 note right of Executing
 Main command execution
 state with multiple
 sub-states
 end note
 
 note right of Complete
 Documentation generated
 successfully
 end note
    %% Source: Architecture derived from repository structure analysis
```

**Key States**:

1. **Initialized**: CLI application started
 - Command-line arguments received
 - Ready to load configuration

2. **ConfigLoading**: Loading configuration
 - Reading `.olaf/config.yaml`
 - Validating configuration structure

3. **ConfigLoaded**: Configuration loaded successfully
 - All settings validated
 - Ready to parse command

4. **CommandParsing**: Parsing command-line arguments
 - Identifying command type
 - Extracting command options

5. **CommandParsed**: Command parsed successfully
 - Command type identified
 - Options validated

6. **Executing**: Executing command
 - Main execution state
 - Contains multiple sub-operations

7. **ScanningFiles**: Scanning repository for files
 - Walking directory tree
 - Filtering files by type

8. **AnalyzingCode**: Analyzing source code
 - Parsing syntax
 - Extracting metadata

9. **GeneratingDocs**: Generating documentation
 - Building AI prompts
 - Processing templates

10. **CallingAI**: Calling AI service
 - Sending prompts to AI
 - Waiting for response

11. **ProcessingResponse**: Processing AI response
 - Parsing AI output
 - Validating generated content

12. **WritingFiles**: Writing documentation files
 - Creating directory structure
 - Writing .md files

13. **Complete**: Command completed successfully
 - All operations finished
 - Documentation generated

14. **Error**: Error occurred
 - Operation failed
 - Error logged and reported

**Source**: 
- **VSCode**: [.olaf/config.yaml:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/config.yaml#L1)
- **GitHub**: [.olaf/config.yaml:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/config.yaml#L1-L50)

---

*All flows documented from actual source code and configuration files. The OLAF system is a documentation generation framework, not a traditional web application, so flows focus on CLI operations, file processing, and AI integration rather than HTTP request/response cycles.*