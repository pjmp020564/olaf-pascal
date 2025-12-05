# doc-external Command Architecture

## Goal
Generate comprehensive external documentation for any codebase, producing MkDocs-ready files with:
- Project overview (`index.md`)
- Technical architecture with Mermaid diagrams (`architecture.md`)
- Control flows and processes (`control-flow.md`)
- Functional use cases (`use-cases.md`)
- MkDocs configuration (`mkdocs.yml`)
- Quality validation report (`VALIDATION_REPORT.md`)

## Execution Flow

```mermaid
graph TD
    Start([User runs doc-external]) --> Phase1[Phase 1: Repository Analysis]
    
    Phase1 --> DualAgent{Dual-Agent Analysis}
    DualAgent --> Infra[InfrastructureAnalyzer<br/>temp: 0.2, tokens: 8192]
    DualAgent --> Code[CodeAnalyzer<br/>temp: 0.2, tokens: 8192]
    
    Infra --> RepoMap[Repository Map<br/>+ Infrastructure Data]
    Code --> RepoMap
    
    RepoMap --> Phase2[Phase 2: Document Generation]
    
    Phase2 --> Parallel{Parallel Generation}
    
    Parallel --> Index[index.md Writer<br/>temp: 0.4, tokens: 6000]
    Parallel --> Arch[architecture.md Writer<br/>temp: 0.4, tokens: 8000]
    Parallel --> Flow[control-flow.md Writer<br/>temp: 0.4, tokens: 10000]
    Parallel --> UC[use-cases.md Writer<br/>temp: 0.4, tokens: 12000]
    
    Index --> Docs[4 Documentation Files]
    Arch --> Docs
    Flow --> Docs
    UC --> Docs
    
    Docs --> Phase3[Phase 3: Post-Processing]
    Phase3 --> RegexFixes[Regex-based Fixes<br/>No AI]
    
    RegexFixes --> Phase4[Phase 4: Validation]
    Phase4 --> Validator[DocumentationValidator<br/>temp: 0.3, tokens: 1500]
    
    Validator --> Report[VALIDATION_REPORT.md]
    
    Report --> Phase5[Phase 5: Save Files]
    Phase5 --> Output[Output Directory]
    
    Output --> Phase6[Phase 6: AI Validation Fixes]
    Phase6 --> FixAgent[ValidationFixAgent<br/>temp: 0.3, tokens: 16000]
    
    FixAgent --> Fixed[Fixed Documentation Files]
    Fixed --> End([Complete])
    
    style Phase1 fill:#e1f5ff
    style Phase2 fill:#ffe1e1
    style Phase3 fill:#fff9e1
    style Phase4 fill:#e1ffe1
    style Phase5 fill:#f0e1ff
    style Phase6 fill:#ffe1f5
    style Parallel fill:#ffcccc
    style DualAgent fill:#ccf0ff
```

## Agent Chain Details

### Phase 1: Repository Analysis (Sequential)

#### Dual-Agent Approach
Two specialized analyzers run in sequence to build a complete repository map:

**1. InfrastructureAnalyzer**
- **Input**: Repository path
- **Output**: Infrastructure analysis
  ```json
  {
    "deployment_configs": [...],
    "external_services": [...],
    "env_variables": [...],
    "proprietary_frameworks": [...]
  }
  ```
- **Temperature**: 0.2 (precise analysis)
- **Max Tokens**: 8,192
- **Purpose**: Detect deployment configs, external services, frameworks

**2. CodeAnalyzer**
- **Input**: Repository path + Infrastructure analysis
- **Output**: Code structure analysis
  ```json
  {
    "controllers": [...],
    "services": [...],
    "middleware": [...],
    "routes": [...]
  }
  ```
- **Temperature**: 0.2 (precise analysis)
- **Max Tokens**: 8,192
- **Purpose**: Sample code from all directories, identify patterns

**Combined Output**: Repository Map
```json
{
  "infrastructure": {...},
  "code_structure": {...},
  "file_paths": [...],
  "technologies": [...]
}
```

---

### Phase 2: Documentation Generation (Parallel)

All four writers run **in parallel** using the same Repository Map.

#### ExternalDocsWriter Agents

**1. index.md Writer**
- **Input**: Repository Map
- **Output**: Project overview markdown
- **Temperature**: 0.4 (balanced creativity)
- **Max Tokens**: 6,000
- **Content**: Overview, tech stack, getting started, key features

**2. architecture.md Writer**
- **Input**: Repository Map
- **Output**: Technical architecture with Mermaid diagrams
- **Temperature**: 0.4
- **Max Tokens**: 8,000
- **Content**: System architecture, components, data flows, patterns

**3. control-flow.md Writer**
- **Input**: Repository Map
- **Output**: Process flows with Mermaid diagrams
- **Temperature**: 0.4
- **Max Tokens**: 10,000
- **Content**: Request flows, workflows, state machines

**4. use-cases.md Writer**
- **Input**: Repository Map + Technical/Business indicators
- **Output**: Functional use cases
- **Temperature**: 0.4
- **Max Tokens**: 12,000
- **Content**: User scenarios, API usage, feature descriptions

**Parallelization**: Uses `ThreadPoolExecutor` to run all 4 writers simultaneously.

---

### Phase 3: Post-Processing (Regex-based)

**DocumentationPostProcessor** (No AI)
- **Input**: Generated markdown files
- **Output**: Cleaned markdown files
- **Operations**:
  - Remove marketing language
  - Add diagram source comments
  - Validate file citations
  - Fix formatting issues
- **Method**: Regex patterns only, no LLM calls

---

### Phase 4: Validation (Sequential)

**DocumentationValidator**
- **Input**: All generated markdown files + Repository path
- **Output**: `VALIDATION_REPORT.md`
- **Temperature**: 0.3 (strict validation)
- **Max Tokens**: 1,500
- **Checks**:
  - Source attribution completeness
  - Accuracy of claims
  - Mermaid diagram syntax
  - Citation validity
  - Documentation standards compliance

**Validation Report Structure**:
```markdown
# Documentation Validation Report

## Executive Summary
[Overall assessment]

## 1. SOURCE ATTRIBUTION ANALYSIS
- Missing citations
- Unverifiable claims

## 2. ACCURACY VALIDATION
- Verified accurate sections
- Potential issues

## 3. MERMAID DIAGRAM QUALITY
- Syntax errors
- Structure issues
```

---

### Phase 5: Save Files (File I/O)

**Output Structure**:
```
output-dir/
├── content/
│   ├── index.md
│   ├── architecture.md
│   ├── control-flow.md
│   └── use-cases.md
├── mkdocs.yml
└── VALIDATION_REPORT.md
```

---

### Phase 6: AI Validation Fixes (Sequential)

**ValidationFixAgent**
- **Input**: 
  - `VALIDATION_REPORT.md` (issues to fix)
  - Generated markdown files
  - Repository path
- **Output**: Fixed markdown files
  ```json
  {
    "fixes_applied": 15,
    "docs_fixed": ["index.md", "architecture.md"],
    "tokens_used": 8500
  }
  ```
- **Temperature**: 0.3 (precise fixes)
- **Max Tokens**: 16,000
- **Process**:
  1. Parse validation report for issues
  2. Detect project language (Go, Python, Java, etc.)
  3. For each doc file with issues:
     - Read current content
     - Generate language-aware fix prompt
     - Call AI to fix issues
     - Overwrite file with fixed version
  4. Track fixes applied

**Language-Aware Fixes**:
- Detects project language from file extensions
- Removes wrong doc standards (e.g., JSDoc in Go projects)
- Applies correct standards (GoDoc, JavaDoc, Python docstrings)
- Adds missing citations
- Fixes Mermaid syntax errors

---

## Agent Parameters Summary

| Agent | Phase | Temperature | Max Tokens | Parallel |
|-------|-------|-------------|------------|----------|
| InfrastructureAnalyzer | 1 | 0.2 | 8,192 | No |
| CodeAnalyzer | 1 | 0.2 | 8,192 | No |
| index.md Writer | 2 | 0.4 | 6,000 | Yes |
| architecture.md Writer | 2 | 0.4 | 8,000 | Yes |
| control-flow.md Writer | 2 | 0.4 | 10,000 | Yes |
| use-cases.md Writer | 2 | 0.4 | 12,000 | Yes |
| DocumentationPostProcessor | 3 | N/A | N/A | No |
| DocumentationValidator | 4 | 0.3 | 1,500 | No |
| ValidationFixAgent | 6 | 0.3 | 16,000 | No |

**Total Max Tokens**: 61,692 tokens (theoretical max if all agents use full allocation)

---

## Temperature Strategy

- **0.2**: Precise analysis (InfrastructureAnalyzer, CodeAnalyzer)
- **0.3**: Strict validation and fixes (Validator, FixAgent)
- **0.4**: Balanced creativity for documentation writing (all Doc Writers)

---

## Data Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Phase1 as Phase 1<br/>Analyzers
    participant Phase2 as Phase 2<br/>Writers
    participant Phase3 as Phase 3<br/>Processor
    participant Phase4 as Phase 4<br/>Validator
    participant Phase6 as Phase 6<br/>FixAgent
    participant Output as File System

    User->>CLI: doc-external --root ./repo
    CLI->>Phase1: Analyze repository
    
    Phase1->>Phase1: InfrastructureAnalyzer<br/>(temp: 0.2, tokens: 8192)
    Phase1->>Phase1: CodeAnalyzer<br/>(temp: 0.2, tokens: 8192)
    Phase1-->>CLI: Repository Map
    
    CLI->>Phase2: Generate docs (parallel)
    
    par Parallel Execution
        Phase2->>Phase2: index.md<br/>(temp: 0.4, tokens: 6000)
    and
        Phase2->>Phase2: architecture.md<br/>(temp: 0.4, tokens: 8000)
    and
        Phase2->>Phase2: control-flow.md<br/>(temp: 0.4, tokens: 10000)
    and
        Phase2->>Phase2: use-cases.md<br/>(temp: 0.4, tokens: 12000)
    end
    
    Phase2-->>CLI: 4 Markdown Files
    
    CLI->>Phase3: Post-process (regex)
    Phase3-->>CLI: Cleaned Files
    
    CLI->>Phase4: Validate
    Phase4->>Phase4: DocumentationValidator<br/>(temp: 0.3, tokens: 1500)
    Phase4-->>CLI: VALIDATION_REPORT.md
    
    CLI->>Output: Save all files
    Output-->>CLI: Files saved
    
    CLI->>Phase6: Fix validation issues
    Phase6->>Phase6: ValidationFixAgent<br/>(temp: 0.3, tokens: 16000)
    Phase6->>Phase6: Detect language
    Phase6->>Phase6: Fix each doc file
    Phase6-->>CLI: Fixed files + summary
    
    CLI->>Output: Overwrite with fixes
    CLI-->>User: ✅ Complete
```

---

## Error Handling

Each phase has graceful degradation:

1. **Phase 1 fails**: Cannot proceed (critical)
2. **Phase 2 partial failure**: Generate remaining docs, warn user
3. **Phase 3 fails**: Continue with unprocessed docs
4. **Phase 4 fails**: Skip validation report, continue
5. **Phase 6 fails**: Keep original docs, warn user

---

## Token Usage Tracking

The system tracks tokens across all phases:

```json
{
  "total_input_tokens": 38963,
  "total_output_tokens": 27987,
  "total_tokens": 66950,
  "api_calls": 5,
  "estimated_cost": "$0.5367"
}
```

**Cost Calculation** (AWS Bedrock Claude Sonnet 4.5):
- Input: $0.003 per 1K tokens
- Output: $0.015 per 1K tokens

---

## Usage Example

```bash
# Generate documentation
cd /path/to/straf-cli
python cli.py doc-external \
  --root /path/to/target/repo \
  --output ./docs \
  --no-branch

# Output structure
docs/
├── content/
│   ├── index.md           # 6K tokens
│   ├── architecture.md    # 8K tokens
│   ├── control-flow.md    # 10K tokens
│   └── use-cases.md       # 12K tokens
├── mkdocs.yml
└── VALIDATION_REPORT.md

# Preview
cd docs
mkdocs serve  # http://localhost:8000
```

---

## Quality Assurance

**Validation Checks**:
- ✅ All claims cite source files with line numbers
- ✅ Mermaid diagrams use valid syntax
- ✅ No marketing language or unsupported claims
- ✅ Documentation standards match project language
- ✅ File citations reference existing files

**AI-Powered Fixes**:
- Removes wrong doc standards (JSDoc in Go, etc.)
- Adds missing file citations
- Fixes Mermaid syntax errors
- Makes unverifiable claims verifiable

---

## Performance

**Typical Execution** (medium-sized repo):
- Phase 1: ~20s (sequential analysis)
- Phase 2: ~90s (parallel generation, bottleneck is use-cases.md)
- Phase 3: <1s (regex processing)
- Phase 4: ~30s (validation)
- Phase 6: ~60s (AI fixes)

**Total**: ~200 seconds (~3.5 minutes)

**Parallelization Benefit**: Phase 2 would take ~240s if sequential (4 docs × 60s avg), but only ~90s parallel (1.5x slowest doc).
