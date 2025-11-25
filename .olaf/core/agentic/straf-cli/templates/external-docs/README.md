# External Documentation Templates

## Overview

This directory contains **reusable, technology-agnostic templates** for generating external documentation from source code. The templates use a placeholder-based approach that separates structure from content generation.

## Template Files

### Core Templates

1. **TEMPLATE_index.md** - Project overview and getting started
2. **TEMPLATE_architecture.md** - System architecture and design
3. **TEMPLATE_control-flow.md** - Process flows and sequences
4. **TEMPLATE_use-cases.md** - Functional use cases

### Configuration Files

- **use-cases-config.schema.json** - JSON schema for use case configuration
- **use-cases-config.example.json** - Example use case configuration

## How It Works

### 1. Template Structure

Templates use placeholders in the format `{{PLACEHOLDER_NAME}}`:

```markdown
# {{PROJECT_NAME}}

## Overview
{{PROJECT_DESCRIPTION}}

## Key Features
{{FEATURE_LIST}}
```

### 2. Loop Constructs

For repeating sections (like multiple use cases):

```markdown
{{#EACH_USE_CASE}}
## Use Case {{USE_CASE_NUMBER}}: {{USE_CASE_TITLE}}
{{USE_CASE_DESCRIPTION}}
{{/EACH_USE_CASE}}
```

### 3. Generation Process

**Phase 1: Discovery**
- Analyze repository code structure
- Discover use cases from controllers/routes
- Apply user-provided use case hints (if any)

**Phase 2: Content Extraction**
- For each placeholder, extract content from actual code
- Use AI to format/structure the content
- Cite source files for all claims

**Phase 3: Template Rendering**
- Replace placeholders with extracted content
- Process loops for repeating sections
- Generate final markdown files

## Use Case Configuration (Optional)

Users can guide use case discovery by providing a JSON configuration file:

### Example: `my-use-cases.json`

```json
{
  "use_cases": [
    {
      "title": "User Registration",
      "description": "Register a new user account",
      "keywords": ["register", "signup", "createUser"],
      "expected_endpoint": "/api/auth/register",
      "expected_files": ["auth.controller.js", "user.service.js"]
    },
    {
      "title": "Product Search",
      "keywords": ["search", "filter", "products"]
    }
  ],
  "discovery_mode": "hybrid"
}
```

### Discovery Modes

- **`auto`**: Automatically discover all use cases from code (default)
- **`guided`**: Only document use cases specified in config file
- **`hybrid`**: Document specified use cases + auto-discover others

### Usage

```bash
# Without use case config (auto-discovery)
python cli.py doc-external --repo ./my-project --output ./docs

# With use case config (guided/hybrid)
python cli.py doc-external --repo ./my-project --output ./docs --use-cases ./my-use-cases.json
```

## Benefits of This Approach

### ✅ Reusability
- Same templates work for Node.js, Python, Java, Go, etc.
- Technology-specific details filled from actual code

### ✅ User Control
- Users can guide use case discovery
- Prevents missing important use cases
- Focuses documentation on what matters

### ✅ Code-First
- Discover use cases FROM code, not assume them
- All content backed by actual source files
- Accurate API endpoints, request/response examples

### ✅ Maintainability
- Templates are simple markdown with placeholders
- Easy to customize structure
- Clear separation: structure (template) vs content (code)

## Customizing Templates

### Adding New Placeholders

1. Add placeholder to template:
```markdown
## Security
{{SECURITY_DETAILS}}
```

2. Update `template_engine.py` to fill it:
```python
data['SECURITY_DETAILS'] = extract_security_info(code_analysis)
```

### Adding New Sections

Just edit the template markdown directly:
```markdown
## New Section Title

{{NEW_SECTION_CONTENT}}
```

### Customizing for Your Organization

1. Copy templates to your own directory
2. Modify structure to match your standards
3. Point tool to your templates: `--templates ./my-templates`

## Example Output

Using these templates on a Node.js REST API:

**Input**: Source code + optional use case config  
**Output**: 4 markdown files (~50KB total) with:
- Actual project name, description, features
- Real API endpoints from routes
- Mermaid diagrams of actual flows
- Use cases discovered from controllers
- All content cited to source files

## Migration from Old Approach

**Old**: Templates analyzed at runtime, structure extracted dynamically  
**New**: Templates are pre-defined, content extracted from code

**Old Use Case Approach**:
- Expected to know all use cases upfront
- Hard-coded in template analysis
- Missed actual functionality

**New Use Case Approach**:
1. Discover use cases FROM code (auto mode)
2. OR guide with user config (guided mode)
3. OR combine both (hybrid mode)
4. THEN document what was found

## Technical Details

### File Structure
```
templates/external-docs/
├── TEMPLATE_index.md              # Index template
├── TEMPLATE_architecture.md        # Architecture template
├── TEMPLATE_control-flow.md        # Control flow template
├── TEMPLATE_use-cases.md           # Use cases template
├── use-cases-config.schema.json    # JSON schema
├── use-cases-config.example.json   # Example config
└── README.md                       # This file
```

### Code Components

- **`template_engine.py`** - Template rendering engine
- **`use_case_discovery.py`** - Use case discovery from code
- **`comprehensive_doc_agents.py`** - AI-powered content generation

### Placeholder Naming Convention

- `UPPER_SNAKE_CASE` for simple values
- `#EACH_ITEM` for loops
- Descriptive names (e.g., `PROJECT_NAME`, not `NAME`)

## Future Enhancements

- [ ] Support for conditional sections ({{#IF_HAS_DATABASE}}...{{/IF}})
- [ ] Template variables ({{VARIABLE:default_value}})
- [ ] Multi-language templates (i18n)
- [ ] Custom template validators
- [ ] Template composition (reusable fragments)

---

**Author**: Strands CLI Team  
**Version**: 2.0  
**Last Updated**: November 2025
