---
task_id: "generate-guide"
task_name: "Generate repo guide document"
dependencies: ["all previous task outputs"]
---

# Task: Generate Repo Guide Document

## Input Context
**Required Context Variables**: All state variables from previous tasks
**Required Files**: Repository analysis results
**Required Tools**: `create_file`, `replace_string_in_file`

## Task Instructions

### 1. Load Guide Template

Read template from `[id:skills_dir]onboard-me/templates/repo-guide-template.md`

### 2. Determine Sections by Depth Mode

**Quick Mode Sections**:
1. Repository Overview
2. Technology Stack
3. Directory Structure  
4. Getting Started (Setup)
5. Build & Run
6. Testing
7. Quick Reference

**Standard Mode Sections** (Quick + these):
8. Architecture Overview
9. Key Dependencies
10. Deployment
11. Common Patterns
12. Troubleshooting

**Deep Mode Sections** (Standard + these):
13. Security Patterns
14. Performance Considerations
15. Documentation Coverage
16. Risk Assessment
17. Contributing Guidelines

### 3. Populate Template Sections

For each section based on `depth_mode`:

#### Repository Overview (All Modes)
- Repository name
- **Primary language and version (+ secondary languages if multi-language)**
- Framework and version (list all for multi-language projects)
- Build tool (list all for multi-language projects)
- **Entry points - categorized by type: CLI tools, web servers, extensions, utilities**
- **Include count of Python scripts with main entry points**
- **Include Go modules found (if applicable)**
- Total files, LOC

#### Technology Stack (All Modes)
- **Language: {primary_language} (+ {secondary_languages} if multi-language)**
- **Framework: {framework} - list for each language if multi-language**
- **Build Tool: {build_tool} - list all if multi-language**
- Test Framework: {test_framework}
- **Key Dependencies - structured by language for multi-language projects**
- **For Go projects: Include go.mod module path and Go version**
- **For Python projects: Include count of executable scripts**

#### Directory Structure (All Modes)
- Format directory_structure as markdown tree
- Include purpose for each directory

#### Getting Started (All Modes)
```markdown
## Prerequisites
- [Language] [version]
- [Build tool] [version]
- [Other requirements]

## Setup
```bash
# Clone repository
git clone [repo_url]

# Install dependencies
{setup_commands}
```

#### Build & Run (All Modes)
```markdown
## Build
{build_commands}

## Run
{run_commands}
```

#### Testing (All Modes)
```markdown
## Test Framework
{test_framework}

## Running Tests
{test_commands}

## Test Structure
- Unit tests: {test_directories.unit}
- Integration tests: {test_directories.integration}
- Test count: ~{test_case_count} tests
```

#### Quick Reference (All Modes)
- Common commands table
- Key files and their purposes
- Environment variables (if detected)

#### Architecture Overview (Standard & Deep)
- High-level architecture description
- Component breakdown from directory_structure
- Data flow (if APIs detected)

#### Key Dependencies (Standard & Deep)
- Detailed dependency analysis
- Version constraints
- Security considerations

#### Deployment (Standard & Deep)
- CI/CD configuration: {ci_cd_platform}
- Container configuration: {dockerfile_exists}
- Deployment platform: {deployment_platform}

#### Security Patterns (Deep Only)
- Authentication mechanisms (if detected)
- Authorization patterns
- Security dependencies

#### Risk Assessment (Deep Only)
- Large/complex files (if LOC > threshold)
- Missing tests (if coverage low)
- Outdated dependencies (if detected)

### 4. Write Guide File

If `is_enrichment == true`:
- Read existing repo-guide.md
- Merge new sections with existing
- Preserve any manual edits in existing sections

Otherwise:
- Create new repo-guide.md from scratch

Write to: `{output_dir}repo-guide.md`

### 5. Create Metadata File

Create `.onboarding-meta.json`:
```json
{
  "timestamp": "{timestamp}",
  "depth_mode": "{depth_mode}",
  "sections_generated": [list of sections],
  "repository": "{repo_name}",
  "primary_language": "{primary_language}",
  "framework": "{framework}",
  "guide_size_lines": {line_count}
}
```

Write to: `{output_dir}.onboarding-meta.json`

## Output Requirements

**Context Variables Created**:
- `guide_file`: Full path to generated repo-guide.md
- `sections_generated`: List of section names included
- `guide_size_lines`: Number of lines in generated guide

**Files Created**:
- `{output_dir}repo-guide.md`
- `{output_dir}.onboarding-meta.json`
