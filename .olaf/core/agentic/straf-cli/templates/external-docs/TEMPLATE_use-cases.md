# Use Cases Documentation

**INSTRUCTIONS**: Document ONLY use cases discovered from actual code (controllers, routes, services).
For EACH use case, generate a user journey or workflow diagram showing the interaction flow.
Use clean, simple Mermaid diagrams with black-on-white styling (NO dark colors).

**CRITICAL DIAGRAM RULES**:
- DO NOT add theme configuration (%%{init: {...}}%%) to any diagram
- DO NOT add custom colors or styling
- Keep diagrams simple and clean - default Mermaid styling only
- Focus on clarity and readability

Include diagrams for:
- User journey flows
- Decision trees
- State transitions
- Alternative/error paths
- System interactions

Follow the example format exactly for consistency.

## Overview

This document describes the functional use cases implemented in {{PROJECT_NAME}}.

**Total Use Cases Documented**: {{USE_CASE_COUNT}}

**EXAMPLE - Overview Text**:
This document describes the key functional use cases supported by the Entity Manager application, including user interactions, system behaviors, and expected outcomes. Each use case includes detailed steps, API examples, business rules, and expected outcomes to provide a comprehensive understanding of the system's capabilities.

---

{{#EACH_USE_CASE}}
## Use Case {{USE_CASE_NUMBER}}: {{USE_CASE_TITLE}}

**Description**: {{USE_CASE_DESCRIPTION}}

**Actors**: {{ACTORS}}

**Preconditions**: 
{{PRECONDITIONS}}

### User Journey Diagram

**Generate a user journey diagram for this use case**:

```mermaid
journey
    title {{USE_CASE_TITLE}}
    section User Actions
      Login: 5: User
      Navigate to page: 4: User
      Fill form: 3: User
      Submit: 4: User
    section System Actions
      Validate input: 3: System
      Process request: 4: System
      Return response: 5: System
    section Result
      Display success: 5: User
```

### Workflow Diagram

**Generate a detailed workflow/flowchart for this use case**:

```mermaid
flowchart TD
    Start([User Action]) --> Auth{Authenticated?}
    Auth -->|No| Login[Redirect to Login]
    Auth -->|Yes| Load[Load Form/Page]
    Load --> Input[User Enters Data]
    Input --> Validate{Valid?}
    Validate -->|No| Error[Show Errors]
    Error --> Input
    Validate -->|Yes| Submit[Submit Request]
    Submit --> Process[System Processes]
    Process --> Result{Success?}
    Result -->|Yes| Success[Show Success]
    Result -->|No| Failure[Show Error]
    Success --> End([Complete])
    Failure --> End
    Login --> End
```

**Main Flow**:
{{MAIN_FLOW_STEPS}}

**Alternative Flows**:
{{ALTERNATIVE_FLOWS}}

**Postconditions**: 
{{POSTCONDITIONS}}

**API Endpoint**: `{{HTTP_METHOD}} {{API_PATH}}`

**Request Example**:
```json
{{REQUEST_EXAMPLE}}
```

**Response Example**:
```json
{{RESPONSE_EXAMPLE}}
```

**Business Rules**:
{{BUSINESS_RULES}}

**Source**: {{SOURCE_FILES}}

---

{{/EACH_USE_CASE}}

**EXAMPLE - Use Case Format**:

## Use Case 1: Component Registration

**Description**: Register a new component in the Entity Manager system with its metadata, owner, and initial status.

**Actors**: 
- Authenticated User (with write permissions)
- System Administrator

**Preconditions**: 
- User is authenticated with valid JWT token
- User has write permissions
- Component name is unique in the system

**Main Flow**:
1. User sends POST request to `/api/components` with component data
2. System validates JWT token and user permissions
3. System validates component data (name, abbreviation, owner)
4. System checks for duplicate component name
5. System creates new component record in database
6. System initializes component with default status "Draft"
7. System records creation in history table
8. System invalidates relevant cache entries
9. System returns created component with HTTP 201

**Alternative Flows**:
- **4a. Duplicate Name**: Return HTTP 409 with error message
- **3a. Invalid Data**: Return HTTP 400 with validation errors
- **2a. Unauthorized**: Return HTTP 401 with authentication error

**Postconditions**: 
- Component exists in database
- History record created
- Cache invalidated
- User notified of success

**API Endpoint**: `POST /api/components`

**Request Example**:
```json
{
  "name": "New Component",
  "abbreviation": "NC",
  "owner": "TeamA",
  "description": "Component description",
  "type": "component"
}
```

**Response Example**:
```json
{
  "id": 123,
  "name": "New Component",
  "abbreviation": "NC",
  "owner": "TeamA",
  "status": "Draft",
  "created_at": "2025-10-22T20:53:00Z"
}
```

**Business Rules**:
- Component name must be unique
- Abbreviation max 10 characters
- Owner must be valid team/user
- Default status is "Draft"
- Creation triggers history entry

**Source**: backend/controllers/component.controller.js:45-89, backend/services/component.service.js:23-67

---

## API Endpoints Summary

| Method | Endpoint | Use Case | Description |
|--------|----------|----------|-------------|
{{API_SUMMARY_TABLE}}

**EXAMPLE - API Summary Table**:
| Method | Endpoint | Use Case | Description |
|--------|----------|----------|-------------|
| POST | /api/components | Component Registration | Create new component |
| GET | /api/components | Component Search | List/search components |
| PUT | /api/components/:id | Component Update | Update component details |
| DELETE | /api/components/:id | Component Deletion | Remove component |
| POST | /api/packages | Package Creation | Add package to component |

## Business Rules Summary

{{BUSINESS_RULES_SUMMARY}}

**EXAMPLE - Business Rules**:
- **Uniqueness**: Component names and abbreviations must be unique system-wide
- **Status Workflow**: Components follow Draft → Review → Approved → Deprecated workflow
- **Authorization**: Write operations require authenticated user with write role
- **Validation**: All input sanitized and validated before database operations
- **History**: All modifications tracked in history table with user attribution
- **Cache**: Cache invalidated on any data modification

---
*All use cases extracted from actual code implementation*
