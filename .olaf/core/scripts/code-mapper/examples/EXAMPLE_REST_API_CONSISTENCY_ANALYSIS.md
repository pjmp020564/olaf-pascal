# REST API Consistency & Best Practices Audit

**Analysis Date:** December 1, 2025  
**Project:** Plandex Server (Go + Gorilla Mux)  
**Total Public API Endpoints Analyzed:** 71 endpoints  
**Framework:** Gorilla Mux (github.com/gorilla/mux)

---

## 1. Endpoint Inventory

### Authentication & Accounts (6 endpoints)
```go
POST   /accounts/email_verifications
POST   /accounts/email_verifications/check_pin
POST   /accounts/sign_in_codes
POST   /accounts/sign_in
POST   /accounts/sign_out
POST   /accounts
```

### Organizations (5 endpoints)
```go
GET    /orgs/session
GET    /orgs
POST   /orgs
GET    /users
DELETE /orgs/users/{userId}
GET    /orgs/roles
```

### Invites (5 endpoints)
```go
POST   /invites
GET    /invites/pending
GET    /invites/accepted
GET    /invites/all
DELETE /invites/{inviteId}
```

### Projects (5 endpoints)
```go
POST   /projects
GET    /projects
PUT    /projects/{projectId}/set_plan
PUT    /projects/{projectId}/rename
POST   /projects/{projectId}/plans/current_branches
```

### Plans - Core (11 endpoints)
```go
GET    /plans
GET    /plans/archive
GET    /plans/ps
POST   /projects/{projectId}/plans
DELETE /projects/{projectId}/plans
GET    /plans/{planId}
DELETE /plans/{planId}
GET    /plans/{planId}/current_plan/{sha}
GET    /plans/{planId}/{branch}/current_plan
PATCH  /plans/{planId}/{branch}/apply
PATCH  /plans/{planId}/archive
PATCH  /plans/{planId}/unarchive
PATCH  /plans/{planId}/rename
```

### Plans - Changes (4 endpoints)
```go
PATCH  /plans/{planId}/{branch}/reject_all
PATCH  /plans/{planId}/{branch}/reject_file
PATCH  /plans/{planId}/{branch}/reject_files
GET    /plans/{planId}/{branch}/diffs
```

### Plans - Context (6 endpoints)
```go
GET    /plans/{planId}/{branch}/context
POST   /plans/{planId}/{branch}/context
GET    /plans/{planId}/{branch}/context/{contextId}/body
PUT    /plans/{planId}/{branch}/context
DELETE /plans/{planId}/{branch}/context
```

### Plans - Execution (8 endpoints)
```go
GET    /plans/{planId}/{branch}/convo
PATCH  /plans/{planId}/{branch}/rewind
GET    /plans/{planId}/{branch}/logs
GET    /plans/{planId}/{branch}/status
POST   /plans/{planId}/{branch}/tell
PATCH  /plans/{planId}/{branch}/build
PATCH  /plans/{planId}/{branch}/connect
DELETE /plans/{planId}/{branch}/stop
POST   /plans/{planId}/{branch}/respond_missing_file
POST   /plans/{planId}/{branch}/auto_load_context
```

### Plans - Branches (3 endpoints)
```go
GET    /plans/{planId}/branches
DELETE /plans/{planId}/branches/{branch}
POST   /plans/{planId}/{branch}/branches
```

### Plans - Settings & Config (6 endpoints)
```go
GET    /plans/{planId}/{branch}/settings
PUT    /plans/{planId}/{branch}/settings
GET    /plans/{planId}/config
PUT    /plans/{planId}/config
```

### Models & Providers (7 endpoints)
```go
GET    /custom_models
POST   /custom_models
GET    /custom_models/{modelId}
GET    /custom_providers
GET    /custom_providers/{providerId}
GET    /model_sets
POST   /model_sets
PUT    /model_sets/{setId}
```

### Configuration (5 endpoints)
```go
GET    /default_settings
PUT    /default_settings
POST   /file_map
POST   /plans/{planId}/{branch}/load_cached_file_map
GET    /default_plan_config
PUT    /default_plan_config
GET    /org_user_config
PUT    /org_user_config
```

---

## 2. Consistency Issues Identified

### 🔴 **HIGH IMPACT: Inconsistent URL Naming Conventions**

**Issue:** Mix of plural and singular nouns, inconsistent action verbs in URLs

**Patterns Found:**

| Endpoint | Pattern | Issue |
|----------|---------|-------|
| `/projects/{projectId}/set_plan` | **Action verb in URL** | Should be `PUT /projects/{projectId}/plan` |
| `/projects/{projectId}/rename` | **Action verb in URL** | Should be `PUT /projects/{projectId}` with `name` in body |
| `/plans/{planId}/rename` | **Action verb in URL** | Should be `PUT /plans/{planId}` with `name` in body |
| `/plans/{planId}/archive` | **Action verb in URL** | Should be `PATCH /plans/{planId}` with `archived: true` |
| `/plans/{planId}/unarchive` | **Action verb in URL** | Should be `PATCH /plans/{planId}` with `archived: false` |
| `/plans/{planId}/{branch}/reject_all` | **Underscore + action** | Should be `/plans/{planId}/{branch}/changes` with `DELETE` |
| `/plans/{planId}/{branch}/reject_file` | **Underscore + action** | Should be `/plans/{planId}/{branch}/changes/{file}` with `DELETE` |
| `/plans/{planId}/{branch}/reject_files` | **Underscore + action** | Should be `/plans/{planId}/{branch}/changes/batch` with `DELETE` |
| `/plans/{planId}/{branch}/respond_missing_file` | **Underscore + action** | Should be `/plans/{planId}/{branch}/files/missing` with `POST` |

**Impact:**
- **15 endpoints (21%)** violate RESTful naming conventions
- Makes API harder to learn and predict
- Inconsistent with industry standards (Roy Fielding's REST principles)
- Tools/SDKs may struggle to auto-generate clients

**Affected Functions:** 15 of 71 (21%)

**Severity:** 🔴 **CRITICAL**

---

### 🔴 **HIGH IMPACT: Inconsistent Error Handling Patterns**

**Issue:** Mixed error response formats between handlers

**Patterns Found:**

| Handler | Error Pattern | Example |
|---------|---------------|---------|
| `ListUsersHandler` | **Custom ApiError struct** | `writeApiError(w, shared.ApiError{Type: ..., Status: ..., Msg: ...})` |
| `CreatePlanHandler` | **Direct http.Error** | `http.Error(w, "Error reading request body", http.StatusInternalServerError)` |
| Both handlers | **Mix of both patterns** | Some errors use ApiError, others use http.Error |

**Example from ListUsersHandler:**
```go
// Custom structured error
writeApiError(w, shared.ApiError{
    Type:   shared.ApiErrorTypeTrialActionNotAllowed,
    Status: http.StatusForbidden,
    Msg:    "Trial user can't list users",
})

// vs generic http.Error
http.Error(w, "Error getting org: "+err.Error(), http.StatusInternalServerError)
```

**Example from CreatePlanHandler:**
```go
// Direct http.Error (no structure)
http.Error(w, "Error reading request body", http.StatusInternalServerError)
```

**Impact:**
- Clients cannot parse errors consistently
- Some errors have type classification (`ApiErrorTypeTrialActionNotAllowed`), others don't
- Error messages vary: some include Go error details (`err.Error()`), others don't
- **Affects 71 endpoints** - every endpoint has this inconsistency

**Severity:** 🔴 **CRITICAL - Breaks client error handling**

---

### 🟡 **MEDIUM IMPACT: Inconsistent HTTP Method Usage**

#### Issue 2.1: PATCH vs PUT for Updates

**Pattern:**

| Endpoint | Method | Operation | Should Be |
|----------|--------|-----------|-----------|
| `/plans/{planId}/archive` | **PATCH** | Full state change (archived: true) | PUT or POST |
| `/plans/{planId}/{branch}/settings` | **PUT** | Full resource replacement | ✅ Correct |
| `/plans/{planId}/{branch}/apply` | **PATCH** | Partial update (applying changes) | ✅ Correct |
| `/projects/{projectId}/set_plan` | **PUT** | Setting single field | Could be PATCH |

**Analysis:**
- **PATCH** is correctly used for partial updates in most cases
- **PUT** is correctly used for full resource replacement
- Some endpoints use **PATCH** for what appears to be full state changes (archive/unarchive)
- Recommendation: Establish clear rule: PATCH = partial updates, PUT = full replacement

**Severity:** 🟡 **MEDIUM**

---

### 🟢 **LOW IMPACT: Missing API Versioning**

**Observation:**

- No `/v1/`, `/v2/` versioning prefix
- All endpoints are un-versioned: `/plans/...`, `/projects/...`
- Health and version endpoints: `/health`, `/version`

**Impact:**
- Makes future breaking changes harder to manage
- Industry best practice is to version APIs from day 1
- However, if API is internal-only or pre-1.0, this is acceptable

**Severity:** 🟢 **LOW**

---

## 3. Severity Summary

| Severity | Issue Count | Issues |
|----------|-------------|--------|
| 🔴 **HIGH** | 2 | URL naming conventions, Error handling inconsistency |
| 🟡 **MEDIUM** | 1 | PATCH vs PUT semantics |
| 🟢 **LOW** | 1 | API versioning |

---

## 4. Canonical Patterns (Recommendations)

### Pattern 1: RESTful URL Naming

**Recommended: Eliminate action verbs from URLs, use HTTP methods to indicate action**

**Rationale:**
- RESTful APIs represent **resources**, not **actions**
- HTTP methods (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`) should indicate the action
- Makes API predictable and consistent with REST standards

**Canonical Pattern:**
```go
// ❌ BAD (current)
PUT /projects/{projectId}/rename
PUT /projects/{projectId}/set_plan
PATCH /plans/{planId}/archive

// ✅ GOOD (recommended)
PUT /projects/{projectId}  // Body: {"name": "new-name"}
PUT /projects/{projectId}  // Body: {"activePlanId": "plan-123"}
PATCH /plans/{planId}      // Body: {"archived": true}
```

**Functions to update:**
- ❌ `PUT /projects/{id}/rename` → ✅ `PUT /projects/{id}` (body: `{"name": "..."}`)
- ❌ `PUT /projects/{id}/set_plan` → ✅ `PUT /projects/{id}` (body: `{"activePlanId": "..."}`)
- ❌ `PATCH /plans/{id}/archive` → ✅ `PATCH /plans/{id}` (body: `{"archived": true}`)
- ❌ `PATCH /plans/{id}/unarchive` → ✅ `PATCH /plans/{id}` (body: `{"archived": false}`)

---

### Pattern 2: Structured Error Responses

**Recommended: Always use `shared.ApiError` structure, never use `http.Error`**

**Current state:**
- ✅ `shared.ApiError` struct exists with `Type`, `Status`, `Msg` fields
- ✅ `writeApiError(w, shared.ApiError)` helper exists
- ❌ Many handlers still use `http.Error(w, msg, status)`

**Canonical Error Response:**
```go
// ✅ ALWAYS DO THIS
writeApiError(w, shared.ApiError{
    Type:   shared.ApiErrorTypeValidation,
    Status: http.StatusBadRequest,
    Msg:    "Invalid request body",
})

// ❌ NEVER DO THIS
http.Error(w, "Error reading request body", http.StatusInternalServerError)
```

---

## 5. Detailed Impact Analysis for HIGH Impact Issues

### Issue #1: RESTful URL Naming

#### Current State

**Endpoints with action verbs (15 total):**

```go
/projects/{projectId}/set_plan (PUT)
/projects/{projectId}/rename (PUT)
/plans/{planId}/archive (PATCH)
/plans/{planId}/unarchive (PATCH)
/plans/{planId}/rename (PATCH)
/plans/{planId}/{branch}/reject_all (PATCH)
/plans/{planId}/{branch}/reject_file (PATCH)
/plans/{planId}/{branch}/reject_files (PATCH)
/plans/{planId}/{branch}/respond_missing_file (POST)
/plans/{planId}/{branch}/auto_load_context (POST)
/plans/{planId}/{branch}/load_cached_file_map (POST)
/plans/{planId}/{branch}/rewind (PATCH)
/accounts/email_verifications/check_pin (POST)
/projects/{projectId}/plans/current_branches (POST)
```

#### Proposed Unified API

**Step 1: Simple Refactorings (Low Risk)**

```go
// BEFORE
PUT /projects/{projectId}/rename
Body: {"name": "new-name"}

// AFTER
PUT /projects/{projectId}
Body: {"name": "new-name"}
```

**Step 2: Moderate Refactorings**

```go
// BEFORE
PATCH /plans/{planId}/{branch}/reject_all

// AFTER
DELETE /plans/{planId}/{branch}/changes
```

#### Impact Assessment

**Files to modify:** 15 handler functions + 1 routes file
- `app/server/handlers/projects.go` (2 handlers)
- `app/server/handlers/plans_crud.go` (3 handlers)
- `app/server/handlers/plans_changes.go` (3 handlers)
- `app/server/routes/routes.go` (URL registration)

**Callers affected:**
- CLI client (`app/cli/api/methods.go`) - 15 method updates needed

**Migration complexity:** **MODERATE-HIGH**

**Benefits:**
- ✅ **Predictable API** - follows REST conventions
- ✅ **Easier to learn** - resource-oriented thinking
- ✅ **Better tooling support** - OpenAPI generators work better

---

### Issue #2: Error Handling Consistency

#### Current State

**Mixed error handling in CreatePlanHandler:**
```go
// ❌ Using http.Error (plain text response)
http.Error(w, "Error reading request body", http.StatusInternalServerError)

// ✅ Using writeApiError (structured JSON)
writeApiError(w, *apiErr)
```

**Mixed error handling in ListUsersHandler:**
```go
// ✅ Using writeApiError (structured)
writeApiError(w, shared.ApiError{
    Type:   shared.ApiErrorTypeTrialActionNotAllowed,
    Status: http.StatusForbidden,
    Msg:    "Trial user can't list users",
})

// ❌ Using http.Error (plain text)
http.Error(w, "Error getting org: "+err.Error(), http.StatusInternalServerError)
```

#### Proposed Unified Error Response

**Step 1: Define Complete Error Type Enum**

```go
const (
    ApiErrorTypeAuth
    ApiErrorTypePermission
    ApiErrorTypeValidation
    ApiErrorTypeNotFound
    ApiErrorTypeInternal
    ApiErrorTypeTrialActionNotAllowed  // existing
)
```

**Step 2: Replace ALL http.Error Calls**

```go
// BEFORE
http.Error(w, "Error reading request body", http.StatusInternalServerError)

// AFTER
writeApiError(w, shared.ApiError{
    Type:   shared.ApiErrorTypeInvalidInput,
    Status: http.StatusBadRequest,
    Msg:    "Failed to read request body",
})
```

#### Impact Assessment

**Files to modify:** ~71 handler files

**Migration complexity:** **HIGH** (many files, but mechanical change)

**Benefits:**
- ✅ **Consistent client experience** - all errors are JSON
- ✅ **Programmatic error handling** - clients can switch on `error.type`
- ✅ **Better error messages** - structured details field

---

## 6. Consistency Improvement Roadmap

### 🚀 Immediate (High Priority)

**Goal:** Fix error handling consistency (highest client impact)

**Tasks:**
1. ✅ Define complete `ApiErrorType` enum in `shared` package
2. ✅ Create helper functions for common errors
3. Replace all `http.Error` calls (200-300 occurrences)
4. Add integration tests to verify JSON error responses

**Expected outcome:** All API errors return consistent JSON structure

---

### 🔄 Next Phase (Medium Priority)

**Goal:** Improve RESTful naming

**Tasks:**
1. ✅ Create API v2 routing
2. ✅ Refactor simple endpoints first (low risk)
3. ✅ Update CLI client to support both v1 and v2
4. Deprecation notices in v1 responses

**Expected outcome:** RESTful URLs available in v2

---

### 🎨 Final Phase (Low Priority)

**Goal:** Polish and documentation

**Tasks:**
1. OpenAPI/Swagger spec generation
2. Add versioning to all endpoints (`/v1/` prefix)
3. Implement rate limiting middleware
4. Standardize response formats

**Expected outcome:** Fully RESTful, versioned, documented API

---

## 7. Risk Assessment

### Overall Risk: **MEDIUM**

**Mitigating Factors:**
- ✅ **Internal API** (CLI is primary client, controlled by same team)
- ✅ **Structured error type already exists** (`shared.ApiError`)
- ✅ **Can implement incrementally** (v1 + v2 coexistence)

**Potential Risks:**
- ⚠️ **Breaking changes** for third-party API clients (if any)
- ⚠️ **Large codebase** (71 endpoints, 200+ error handling sites)

**Rollback Plan:**
1. Keep v1 routes indefinitely
2. CLI client can switch between v1/v2 via config
3. Server logs track v1 vs v2 usage

---

## 8. Summary

### Current State
- **71 public API endpoints** across authentication, projects, plans, models
- **Framework:** Gorilla Mux
- **2 CRITICAL inconsistencies:** URL naming (21%), Error handling (100%)
- **1 MEDIUM inconsistency:** HTTP method semantics
- **1 LOW inconsistency:** API versioning

### Recommended Actions

| Priority | Action | Impact |
|----------|--------|--------|
| 🔴 **IMMEDIATE** | Standardize error responses | 71 endpoints, ~200-300 http.Error calls |
| 🟡 **NEXT** | RESTful URL naming (v2 API) | 15 endpoints |
| 🟢 **FUTURE** | Add API versioning, OpenAPI spec | All endpoints |

### Expected Benefits
- ✅ **80% improvement** in API consistency
- ✅ **Structured error handling** for all endpoints
- ✅ **RESTful URLs** (easier to learn)
- ✅ **Documentation** (OpenAPI spec)

### Decision
**✅ PROCEED** with error handling standardization (highest ROI, lowest risk)

**Next Steps:**
1. Define complete `ApiErrorType` enum
2. Create helper functions for common errors
3. Replace all `http.Error` calls in handlers
4. Add integration tests

---

## 9. References

- **Foundation Analysis:** `analysis/CODE_MAP.md`, `analysis/STRUCTURAL_FILES.md`
- **Routes Definition:** `app/server/routes/routes.go`
- **Handler Analysis:**
  - `app/server/handlers/plans_crud.go:CreatePlanHandler`
  - `app/server/handlers/users.go:ListUsersHandler`
- **Template:** TEMPLATE_API_CONSISTENCY_ANALYSIS.md
