# Critical Inputs for Stack Trace Analysis

## Required Inputs (Must Have)

### 1) **The Stack Trace Itself**
```
ABSOLUTELY CRITICAL:
├── Full exception type and message
├── Complete call stack with file:line:method
├── Thread name and context
├── Timestamp
├── Any chained exceptions (causes)
└── Error context (request ID, user ID, etc.)
```

**Why critical**: Without this, there's nothing to analyze. The stack trace is the starting point that tells you exactly where the failure occurred.

---

## Critical Cartography Elements (Cannot Work Without These)

### 2) **Code Map with Exact Line Numbers**
```
ABSOLUTELY CRITICAL:
├── File → Line number → Code mapping
├── Method signatures and parameters
├── Variable declarations and types
├── Import statements and dependencies
└── Class structure and inheritance
```

**Why critical**: The LLM needs to see the exact code at the failing line to understand what's happening. Without line-level mapping, it's just guessing.

### 3) **Call Graph (Static)**
```
ABSOLUTELY CRITICAL:
├── Who calls the failing method
├── What the failing method calls
├── Entry points to the failing code
├── Interface implementations
└── Inheritance hierarchy
```

**Why critical**: Understanding the flow that led to the error is essential. The LLM needs to trace how the problematic state was created.

### 4) **Dependency Graph**
```
ABSOLUTELY CRITICAL:
├── Module → Module dependencies
├── External library dependencies
├── Service dependencies
├── Database connections
└── Configuration dependencies
```

**Why critical**: Many errors are caused by dependency issues (wrong version, missing dependency, circular dependency).

---

## Highly Important Elements (Significantly Impact Analysis Quality)

### 5) **Configuration Map**
```
HIGHLY IMPORTANT:
├── Environment variables used by failing code
├── Feature flags affecting the code path
├── Resource limits (memory, threads, connections)
├── Database connection settings
└── External service endpoints
```

**Why important**: Many stack traces are caused by configuration issues (wrong values, missing settings, resource limits).

### 6) **Test Coverage Map**
```
HIGHLY IMPORTANT:
├── Which tests cover the failing method
├── Test scenarios and edge cases
├── Mock boundaries and limitations
├── Integration test coverage
└── Test failure history
```

**Why important**: Helps understand if the error scenario was tested and what test scenarios need to be added for the fix.

### 7) **Hotspots & Change History**
```
HIGHLY IMPORTANT:
├── Recent changes to failing file
├── Git blame for the failing line
├── Change frequency and churn
├── Bug history in this area
└── Ownership information
```

**Why important**: Recent changes often introduce bugs. Knowing who owns the code helps with context and potential fixes.

---

## Useful Elements (Improve Analysis Depth)

### 8) **API Inventory**
```
USEFUL:
├── REST endpoints that call failing code
├── Message queue consumers
├── Scheduled jobs
├── External service calls
└── Data access patterns
```

**Why useful**: Helps understand the business context and impact of the error.

### 9) **Error Handling Map**
```
USEFUL:
├── Exception handling patterns in the code
├── Logging locations and levels
├── Error propagation paths
├── Retry mechanisms
└── Circuit breaker patterns
```

**Why useful**: Shows how errors are supposed to be handled and why this one wasn't caught.

### 10) **Data Schema Map**
```
USEFUL:
├── Database tables accessed
├── Entity relationships
├── Data validation rules
├── Data transformations
└── Migration history
```

**Why useful**: Many errors are data-related (null values, type mismatches, constraint violations).

---

## Context Elements (Help with Understanding)

### 11) **Domain Glossary**
```
CONTEXT:
├── Business term → Code mapping
├── Entity purposes and relationships
├── Business rules
├── User roles and permissions
└── System boundaries
```

**Why helpful**: Helps the LLM understand the business context of the failing code.

### 12) **Architecture Document**
```
CONTEXT:
├── System overview
├── Component interactions
├── Data flow diagrams
├── Deployment architecture
└── Technology stack
```

**Why helpful**: Provides high-level understanding of how the failing component fits into the system.

---

## Minimum Viable Cartography (Absolute Minimum to Work)

If you had to prioritize, here's the bare minimum:

```
MINIMUM VIABLE:
├── 1) Stack trace (obviously)
├── 2) Code map with line numbers
├── 3) Basic call graph
└── 4) Dependency graph

With just these 4, the LLM can:
├── See the failing code
├── Understand the call flow
├── Identify direct dependencies
└── Make basic fix recommendations
```

---

## Input Quality Requirements

### Stack Trace Quality
```
GOOD STACK TRACE:
├── Complete exception type and message
├── Full call stack (no truncation)
├── Line numbers for all frames
├── Thread context
├── Timestamp
└── Correlation ID (if available)

BAD STACK TRACE:
├── Truncated call stack
├── Missing line numbers
├── No exception message
├── No context
└── Old/unrelated error
```

### Code Map Quality
```
GOOD CODE MAP:
├── Up-to-date with current code
├── Accurate line numbers
├── Complete method signatures
├── Import resolution
└── Type information

BAD CODE MAP:
├── Out of sync with code
├── Missing line numbers
├── Incomplete signatures
├── Unresolved imports
└── Missing type info
```

---

## Real-World Example

### Minimal Working Set
```
INPUTS:
├── Stack trace: NullPointerException at UserService.java:45
├── Code map: Line 45 shows user.getAddress().getCity()
├── Call graph: UserController.updateUser() → UserService.processUser()
├── Dependencies: UserService uses UserRepository, Address entity

LLM CAN DETERMINE:
├── Exact failing code
├── Who called it
├── What dependencies are involved
├── Likely cause (null address)
├── Basic fix (add null check)
```

### Enhanced Working Set
```
ADDITIONAL INPUTS:
├── Configuration: Address is optional in business rules
├── Test coverage: No test for null address case
├── Recent changes: Address field made nullable 2 weeks ago
├── Hotspots: UserService has high churn rate

LLM CAN ADD:
├── Business context (address is optional)
├── Why not caught (missing test)
├── When introduced (recent change)
├── Risk assessment (high churn area)
├── Better fix strategy (validate upstream)
```

---

## Summary: Critical vs Nice-to-Have

### **Cannot Work Without (Deal Breakers)**
1. Stack trace with line numbers
2. Code map with exact line mapping
3. Basic call graph
4. Dependency graph

### **Significantly Impacts Quality**
5. Configuration map
6. Test coverage map
7. Change history/ownership

### **Improves Understanding**
8. API inventory
9. Error handling patterns
10. Data schema

### **Provides Context**
11. Domain glossary
12. Architecture docs

The LLM can provide basic analysis with just the first 4 elements, but the quality and accuracy of recommendations improve dramatically with the full cartography.
