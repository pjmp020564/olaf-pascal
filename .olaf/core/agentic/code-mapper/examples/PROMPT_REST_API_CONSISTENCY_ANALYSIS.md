# Prompt: REST API Consistency & Best Practices Audit

## When to Use This Prompt

Use this prompt when you need to:
- Audit REST API endpoints for consistency across a codebase
- Identify violations of RESTful naming conventions
- Check for error handling inconsistencies
- Validate HTTP method usage (GET, POST, PUT, PATCH, DELETE)
- Ensure authentication/authorization patterns are consistent
- Prepare an API improvement roadmap

## Prerequisites

1. Run foundation analysis on the target project:
   ```bash
   cd /path/to/project
   python /path/to/code-mapper/run.py --foundation . --output-dir ./analysis
   ```

2. Identify the web framework from STRUCTURAL_FILES.md (e.g., Express, Spring Boot, Flask, Gorilla Mux)

## Prompt Template

```
I need to audit REST API endpoints for consistency and adherence to best practices. Please:

1. Run foundation analysis and identify all endpoints (see Prompt 1 steps 1-3)

2. **Identify the web framework** from STRUCTURAL_FILES.md:
   - **Python:** Flask, FastAPI, Django REST, Tornado
   - **JavaScript/TypeScript:** Express, NestJS, Fastify, Koa
   - **Java:** Spring Boot, JAX-RS, Jersey
   - **Go:** Gin, Echo, Chi, Gorilla Mux, net/http
   - **C#/.NET:** ASP.NET Core, WebAPI

3. **Find route definitions:**
   
   For Go (Gorilla Mux):
   ```bash
   grep -rn "HandleFunc\|Router\|mux\." app/server --include="*.go" | head -100
   cat app/server/routes/routes.go
   ```
   
   For Python (Flask):
   ```bash
   grep -rn "@app.route\|@router\." . --include="*.py" | head -100
   ```
   
   For JavaScript (Express):
   ```bash
   grep -rn "app\.\(get\|post\|put\|delete\|patch\)\|router\." . --include="*.js" --include="*.ts" | head -100
   ```
   
   For Java (Spring Boot):
   ```bash
   grep -rn "@GetMapping\|@PostMapping\|@RequestMapping" . --include="*.java" | head -100
   ```

4. **Analyze REST API consistency across:**

   **a) Naming conventions:**
   - Plural vs singular nouns: `/user` vs `/users`
   - Verb usage: `/getUser` (❌) vs `/users/{id}` (✅)
   - Case style: camelCase vs snake_case vs kebab-case
   - Nesting patterns: `/users/{id}/posts` consistency

   **b) Response format consistency:**
   Use contextual read to analyze response structures:
   ```bash
   python /path/to/code-mapper/run.py --contextual-read "api/users.py:get_user" --show-related-code
   python /path/to/code-mapper/run.py --contextual-read "api/plans.py:create_plan" --show-related-code
   ```
   
   Check for:
   - Success responses: `{"data": {...}}` vs `{...}` vs `{"result": {...}}`
   - Error responses: `{"error": "..."}` vs `{"message": "..."}` vs structured errors
   - Pagination: `{"page": 1, "items": [...]}` vs `{"data": [...], "meta": {...}}`

   **c) HTTP status code usage:**
   - 200 vs 201 for creation
   - 204 vs 200 for deletion
   - 404 vs 400 for not found
   - 401 vs 403 for auth failures

   **d) Authentication patterns:**
   - Header-based: `Authorization: Bearer <token>`
   - Cookie-based
   - API key: `X-API-Key`
   - Inconsistent usage across endpoints

5. **Check REST best practices violations:**
   - ❌ Using GET for state-changing operations
   - ❌ Action verbs in URLs (`/users/activate` vs `/users/{id}` with PATCH)
   - ❌ Inconsistent error handling (mix of JSON and plain text)
   - ❌ No CORS configuration
   - ❌ Sensitive data in URLs/query params
   - ❌ No API versioning (/v1/, /v2/)
   - ❌ PATCH vs PUT usage incorrect

6. **Document inconsistencies** with:
   - **Severity classification:** 🔴 HIGH, 🟡 MEDIUM, 🟢 LOW
   - List all patterns found
   - Count affected endpoints
   - Recommended canonical pattern
   - Files to update

7. Generate REST API improvement roadmap using phases from TEMPLATE_API_CONSISTENCY_ANALYSIS.md

Output: Consistency audit report with prioritized improvements
```

## Example Execution

**Step 1: Foundation analysis**
```bash
cd /c/Users/ppaccaud/coderepos/plandex
python /c/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/agentic/code-mapper/run.py --foundation . --output-dir ./analysis
```

**Step 2: Identify framework**
```bash
head -100 /c/Users/ppaccaud/coderepos/plandex/analysis/STRUCTURAL_FILES.md
# Found: app/server/go.mod (Go project with Gorilla Mux)
```

**Step 3: Find route definitions**
```bash
cat /c/Users/ppaccaud/coderepos/plandex/app/server/routes/routes.go | head -200
```

**Step 4: Analyze handler implementations**
```bash
cd /c/Users/ppaccaud/coderepos/plandex
python /c/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/agentic/code-mapper/run.py --contextual-read "app/server/handlers/plans_crud.go:CreatePlanHandler" --show-related-code
python /c/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/agentic/code-mapper/run.py --contextual-read "app/server/handlers/users.go:ListUsersHandler" --show-related-code
```

**Step 5: Compile findings**

Found issues:
- **HIGH:** 15 endpoints (21%) use action verbs in URLs (`/projects/{id}/rename` instead of `PUT /projects/{id}`)
- **HIGH:** Mixed error handling (some use structured `ApiError`, others use plain `http.Error`)
- **MEDIUM:** Inconsistent PATCH vs PUT usage
- **LOW:** No API versioning

**Step 6: Create improvement roadmap**

Using TEMPLATE_API_CONSISTENCY_ANALYSIS.md structure:
- Immediate: Fix error handling (use structured errors everywhere)
- Next: Refactor URLs to be RESTful (v2 API)
- Future: Add API versioning, OpenAPI spec

## Severity Classification

Use these criteria to classify issues:

### 🔴 **CRITICAL / HIGH**
- Breaks client error handling (inconsistent response formats)
- Violates REST fundamentals (action verbs in URLs, wrong HTTP methods)
- Security issues (missing auth, sensitive data in URLs)
- Affects majority of endpoints (>20%)

### 🟡 **MEDIUM**
- Semantic inconsistencies (PATCH vs PUT confusion)
- Discoverability issues (no clear patterns)
- Performance concerns (missing pagination, no caching)
- Affects 10-20% of endpoints

### 🟢 **LOW**
- Style inconsistencies (parameter naming)
- Missing nice-to-haves (API versioning for v1.0)
- Documentation gaps
- Affects <10% of endpoints

## Output Structure

Use TEMPLATE_API_CONSISTENCY_ANALYSIS.md for the report structure:

1. **Endpoint Inventory** - Group by resource type
2. **Consistency Issues** - Classify by severity
3. **Severity Summary** - Table of issue counts
4. **Canonical Patterns** - Recommended approach for each issue
5. **Detailed Impact Analysis** - Deep dive on HIGH issues
6. **Improvement Roadmap** - Phased approach (Immediate/Next/Future)
7. **Risk Assessment** - Migration complexity, rollback plan
8. **Summary** - Current state, recommended actions, expected benefits

## Tips for Analysis

**Finding route patterns quickly:**
```bash
# Count endpoints by HTTP method
grep -o 'Methods("[A-Z]*")' routes.go | sort | uniq -c

# Find all PUT/PATCH endpoints (often where inconsistencies occur)
grep 'PUT\|PATCH' routes.go

# Find action verbs in URLs
grep -E '/(set|get|create|delete|update|rename|archive)_' routes.go
```

**Checking error handling patterns:**
```bash
# Find http.Error calls (likely inconsistent)
grep -r "http\.Error" app/server/handlers/ | wc -l

# Find structured error calls
grep -r "writeApiError\|ApiError{" app/server/handlers/ | wc -l
```

**Analyzing auth patterns:**
```bash
# Find auth middleware/decorators
grep -r "@auth\|@require_auth\|Authenticate(" app/server/
```

## Common REST API Issues to Check

- [ ] Action verbs in URLs (`/users/activate` vs `PATCH /users/{id}`)
- [ ] Inconsistent pluralization (`/user/{id}` vs `/users/{id}`)
- [ ] Wrong HTTP methods (GET for mutations, POST for queries)
- [ ] Mixed error formats (JSON vs plain text vs HTML)
- [ ] No API versioning
- [ ] Inconsistent auth (some endpoints check permissions, others don't)
- [ ] Missing pagination on list endpoints
- [ ] Sensitive data in query params
- [ ] No rate limiting
- [ ] CORS misconfiguration

## Related Prompts

- **Prompt 1:** Foundation Documentation (run first to map codebase)
- **API Security Analysis:** Check auth/validation patterns
- **API Performance Analysis:** Identify N+1 queries, caching issues
- **GraphQL Schema Analysis:** For GraphQL APIs instead of REST
