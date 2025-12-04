# API Documentation Generation

## Command Purpose
Generate comprehensive, verified API documentation by reverse-engineering code rather than relying on existing (potentially outdated) documentation.

## Inputs

### Mandatory
- **Repository path**: Link to the repository to analyze
- **Output folder**: Directory where generated files will be saved

### Optional
- **Documentation folder**: Path to existing human-readable API documentation (Markdown or text files)
- **Specification files**: Path to machine-readable API specifications (Swagger/OpenAPI, WSDL/SOAP, or GraphQL schema)
- **Test folder**: Path to existing test files (Postman collections, SoapUI projects, GraphQL queries)
- **Documentation template**: Path to a template file for formatting generated documentation    

## Outputs

All outputs are timestamped with format: `YYYYMMDD_HHMMSS`

- **Documentation files**: Versioned human-readable documentation (Markdown)
- **Test files**: Versioned test suites
  - REST: Postman collections (JSON)
  - SOAP: SoapUI projects (XML)
  - GraphQL: Query collections (JSON/GraphQL)
- **Specification files**: Versioned technical specifications
  - REST: Swagger/OpenAPI (JSON/YAML)
  - SOAP: WSDL (XML)
  - GraphQL: Schema definitions (GraphQL SDL)
- **Test data**: CSV files containing sample request/response data for each endpoint

## Objective
Create verified, up-to-date documentation of all API endpoints by analyzing source code, then validate/update existing documentation, tests, and specifications accordingly.



## Process Steps

### Step 1: API Discovery & Inventory
**Approach**: Mix of Python code analysis and agentic calls

1. **Scan repository** for API endpoints in supported languages:
   - **Java** (Spring Boot, JAX-RS, etc.)
   - **Python** (Flask, FastAPI, Django, etc.)
   - **Go** (net/http, Gin, Echo, etc.)
   - **C#** (ASP.NET Core, WCF, etc.)
   - **C/C++** (REST frameworks, gRPC, etc.)
2. **Extract API signatures** using tree-sitter or AST parsing:
   - Endpoint/route
   - HTTP method (GET, POST, etc.) or GraphQL operation type (Query, Mutation, Subscription)
   - Input parameters/arguments
   - Output/response structure
   - Existing code comments/descriptions
3. **Cross-reference** each discovered API against:
   - Existing documentation files (if provided)
   - Existing test files: Postman, SoapUI, GraphQL queries (if provided)
   - Technical specifications: Swagger/OpenAPI, WSDL, GraphQL schema (if provided)
4. **Create inventory table** marking each endpoint:
   - ✓ Has documentation
   - ✓ Has tests (Postman/SoapUI/GraphQL)
   - ✓ Has technical specification
   - ✓ Has test data (CSV)

### Step 2: Analysis & Generation
**Approach**: Primarily agentic calls with Python for file operations. Design for parallelization.

For each endpoint:
1. **Thoroughly analyze code** to understand behavior and logic
2. **Generate/update documentation**:
   - Create if missing
   - Verify and update if inaccurate
3. **Generate/update tests** in appropriate format:
   - **REST**: Postman collections with example and edge case requests
   - **SOAP**: SoapUI projects with example and edge case test cases
   - **GraphQL**: Query collections with example and edge case operations
   - Include tests for first-time users and QA testers
   - Verify and update existing tests if inaccurate
4. **Generate/update specifications**:
   - **REST**: Swagger/OpenAPI (JSON/YAML)
   - **SOAP**: WSDL (XML)
   - **GraphQL**: Schema definitions (GraphQL SDL)
   - Create if missing, verify/update if inaccurate
5. **Generate test data** (CSV format):
   - Columns: endpoint, method/operation, request_payload, expected_response, test_type (example/edge_case)
   - Include realistic sample data for each endpoint
   - Cover both success and error scenarios

### Step 3: Save & Report
**Approach**: Pure Python or agents

1. Save all generated artifacts to output folder with timestamp:
   - `documentation_YYYYMMDD_HHMMSS.md`
   - `tests_rest_YYYYMMDD_HHMMSS.json` (Postman collection)
   - `tests_soap_YYYYMMDD_HHMMSS.xml` (SoapUI project)
   - `tests_graphql_YYYYMMDD_HHMMSS.json` (GraphQL queries)
   - `specification_rest_YYYYMMDD_HHMMSS.json` (Swagger/OpenAPI)
   - `specification_soap_YYYYMMDD_HHMMSS.wsdl` (WSDL)
   - `specification_graphql_YYYYMMDD_HHMMSS.graphql` (GraphQL schema)
   - `test_data_YYYYMMDD_HHMMSS.csv` (Test data for all endpoints)
2. Generate final report including:
   - Total APIs discovered (by type: REST, SOAP, GraphQL)
   - Total APIs by language (Java, Python, Go, C#, C/C++)
   - APIs documented/tested/specified
   - Token usage statistics
   - Estimated cost
   - Total execution time

## Technical Requirements

- **Supported API types**: REST, SOAP, GraphQL
- **Supported programming languages**: Java, Python, Go, C#, C/C++
- **Test formats**: 
  - Postman collections (JSON) for REST
  - SoapUI projects (XML) for SOAP
  - GraphQL query collections (JSON) for GraphQL
- **Test data format**: CSV with columns: endpoint, method/operation, request_payload, expected_response, test_type
- **Output language**: All documentation and reports in English
- **Accuracy**: Be precise; do not invent information if unsure
- **Efficiency**: Parallelize operations where possible (especially Step 2)
- **Memory**: Use local memory appropriately
- **Output**: Only save useful artifacts (no unnecessary documents)
- **Feedback**: Provide verbose progress updates when requested

