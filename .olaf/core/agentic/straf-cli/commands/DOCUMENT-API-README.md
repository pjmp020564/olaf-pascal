# Document-API Command

Comprehensive API documentation generation command for the Strands CLI.

## Overview

The `document-api` command is a production-ready tool that generates verified, up-to-date API documentation by analyzing source code rather than relying on existing (potentially outdated) documentation. It supports REST, SOAP, and GraphQL APIs across multiple programming languages.

## Features

- **Multi-Language Support**: Java, Python, Go, C#, C/C++
- **Multi-API Type Support**: REST, SOAP, GraphQL
- **Tree-sitter AST Parsing**: Accurate API endpoint discovery
- **Parallel Processing**: Uses AWS Strands workflow tool for efficient generation
- **Comprehensive Output**:
  - Human-readable Markdown documentation
  - Test suites (Postman collections, SoapUI projects, GraphQL queries)
  - Technical specifications (OpenAPI/Swagger, WSDL, GraphQL SDL)
  - CSV test data with sample requests/responses
- **Cross-Reference**: Validates against existing docs, tests, and specs
- **Token Tracking**: Monitors usage and estimates costs

## Usage

### Basic Usage

```bash
# Generate API documentation for a repository
python cli.py document-api --repo ./my-service --output ./api-docs
```

### With Existing Artifacts

```bash
# Cross-reference with existing documentation, tests, and specifications
python cli.py document-api \
  --repo ./my-service \
  --output ./api-docs \
  --doc-folder ./existing-docs \
  --spec-folder ./swagger \
  --test-folder ./tests
```

### Verbose Mode

```bash
# Show detailed progress and token usage
python cli.py --verbose document-api --repo ./my-api --output ./docs
```

## Command-Line Options

| Option | Required | Description |
|--------|----------|-------------|
| `--repo PATH` | Yes | Repository path to analyze for API endpoints |
| `--output DIR` | Yes | Output folder for generated files |
| `--doc-folder PATH` | No | Existing documentation folder for cross-reference |
| `--spec-folder PATH` | No | Existing specification folder (Swagger/WSDL) |
| `--test-folder PATH` | No | Existing test folder (Postman/SoapUI) |

## Workflow

The command executes a three-stage workflow:

### Stage 1: Discovery & Inventory

- **Technology**: Python + tree-sitter
- **Purpose**: Scan repository for API endpoints
- **Actions**:
  - Parse source files using tree-sitter AST
  - Extract API signatures (endpoints, methods, parameters, responses)
  - Cross-reference with existing documentation/tests/specs
  - Create inventory table with coverage markers

### Stage 2: Analysis & Generation

- **Technology**: AWS Strands agents with workflow and think tools
- **Purpose**: Deep analysis and parallel generation
- **Actions**:
  - Analyze code to understand behavior (uses think tool)
  - Generate/update Markdown documentation
  - Generate test suites (Postman/SoapUI/GraphQL)
  - Generate specifications (OpenAPI/WSDL/GraphQL SDL)
  - Generate CSV test data with sample payloads
  - Parallelize processing for efficiency

### Stage 3: Save & Report

- **Technology**: Python
- **Purpose**: Write artifacts and generate report
- **Actions**:
  - Save all files with timestamps (YYYYMMDD_HHMMSS)
  - Generate comprehensive report
  - Track token usage and costs

## Output Files

All files are timestamped with format `YYYYMMDD_HHMMSS`:

| File | Description |
|------|-------------|
| `documentation_YYYYMMDD_HHMMSS.md` | Human-readable API documentation |
| `tests_rest_YYYYMMDD_HHMMSS.json` | Postman collection for REST APIs |
| `tests_soap_YYYYMMDD_HHMMSS.xml` | SoapUI project for SOAP APIs |
| `tests_graphql_YYYYMMDD_HHMMSS.json` | GraphQL query collection |
| `specification_rest_YYYYMMDD_HHMMSS.json` | OpenAPI/Swagger specification |
| `specification_soap_YYYYMMDD_HHMMSS.wsdl` | WSDL specification |
| `specification_graphql_YYYYMMDD_HHMMSS.graphql` | GraphQL schema (SDL) |
| `test_data_YYYYMMDD_HHMMSS.csv` | Sample test data |
| `generation_report_YYYYMMDD_HHMMSS.json` | Execution report with statistics |

## CSV Test Data Format

The generated CSV file contains the following columns:

| Column | Description |
|--------|-------------|
| `endpoint` | API endpoint path |
| `method_operation` | HTTP method or GraphQL operation |
| `request_payload` | Sample request body (JSON) |
| `expected_response` | Expected response (JSON) |
| `test_type` | `example` or `edge_case` |

## Supported Languages & Frameworks

### Java
- **Frameworks**: Spring Boot, JAX-RS
- **Patterns**: `@RestController`, `@RequestMapping`, `@GetMapping`, `@PostMapping`, `@Path`

### Python
- **Frameworks**: Flask, FastAPI, Django
- **Patterns**: `@app.route()`, `@app.get()`, `@app.post()`, `urlpatterns`

### Go
- **Frameworks**: net/http, Gin, Echo
- **Patterns**: `http.HandleFunc()`, `router.GET()`, `router.POST()`, `e.GET()`

### C#
- **Frameworks**: ASP.NET Core, WCF
- **Patterns**: `[HttpGet]`, `[HttpPost]`, `[Route]`

### C/C++
- **Frameworks**: CROW, Pistache, cpp-httplib
- **Patterns**: `CROW_ROUTE()`, basic REST endpoints

## Examples

### Example 1: Spring Boot REST API

```bash
# Analyze a Spring Boot repository
python cli.py document-api \
  --repo ./spring-boot-api \
  --output ./docs
```

**Output**:
- Documentation for all `@RestController` endpoints
- Postman collection with example requests
- OpenAPI specification
- CSV test data

### Example 2: FastAPI with Existing Docs

```bash
# Cross-reference with existing Swagger spec
python cli.py document-api \
  --repo ./fastapi-service \
  --output ./generated-docs \
  --spec-folder ./swagger
```

**Output**:
- Updated documentation
- Tests for undocumented endpoints
- Unified OpenAPI specification

### Example 3: Multi-Language Microservices

```bash
# Analyze microservices repository with Java, Python, and Go services
python cli.py --verbose document-api \
  --repo ./microservices \
  --output ./api-docs
```

**Output**:
- Documentation for APIs across all languages
- Language-specific test suites
- Consolidated report with language breakdown

## Error Handling

The command handles various error scenarios:

| Error | Response |
|-------|----------|
| Repository not found | Clear error with path validation |
| No APIs discovered | Warning with supported languages list |
| Partial generation | Saves completed artifacts, reports failures |
| Stage failure | Error with specific stage and recovery options |

## Requirements

### Python Dependencies

```bash
pip install boto3 pyyaml requests beautifulsoup4
```

### Optional Dependencies

```bash
# For improved accuracy (recommended)
pip install tree-sitter
```

## Best Practices

1. **Run in verbose mode** initially to understand the process:
   ```bash
   python cli.py --verbose document-api --repo ./api --output ./docs
   ```

2. **Provide existing artifacts** for better cross-reference:
   ```bash
   python cli.py document-api \
     --repo ./api \
     --output ./docs \
     --doc-folder ./existing-docs \
     --test-folder ./existing-tests
   ```

3. **Review generated files** before integrating:
   - Check documentation accuracy
   - Validate test data
   - Verify specifications

4. **Use version control** for output:
   ```bash
   git add api-docs/
   git commit -m "Add generated API documentation"
   ```

## Architecture

The command follows AWS Strands patterns:

- **Workflow Tool**: Orchestrates multi-stage processing
- **Think Tool**: Deep code analysis for complex endpoints
- **Parallel Processing**: Concurrent endpoint processing
- **Memory Management**: Agent context preservation
- **Error Recovery**: Stage-level error handling

## Limitations

- **Tree-sitter availability**: Falls back to regex if not installed
- **Complex routing**: May miss dynamic routes or complex patterns
- **Custom frameworks**: Limited support for proprietary frameworks
- **Code quality**: Accuracy depends on code quality and documentation

## Troubleshooting

### No APIs Discovered

**Problem**: Command reports "No APIs found in repository"

**Solutions**:
- Verify repository contains supported API code
- Check that API files are not in excluded directories (node_modules, venv, etc.)
- Review supported frameworks list
- Run with `--verbose` to see what was scanned

### Partial Results

**Problem**: Some endpoints are missing from generated documentation

**Solutions**:
- Check if endpoints use non-standard patterns
- Review source files for syntax errors
- Ensure all framework imports are present
- Examine logs for parsing errors

### Performance Issues

**Problem**: Command takes too long to execute

**Solutions**:
- Reduce repository size (exclude test/vendor directories)
- Ensure sufficient AWS Bedrock quotas
- Check network connectivity
- Consider processing subsets of APIs

## Related Commands

- `analyze`: Multi-step workflow with subagents
- `doc-external`: External MkDocs documentation generation
- `jsdoc-gen`: Inline JSDoc documentation generation
- `researcher`: Agent-driven research workflows

## Support

For issues or questions:
1. Check the logs in verbose mode
2. Review the universal coding standards
3. Consult AWS Strands documentation
4. Open an issue with reproduction steps
