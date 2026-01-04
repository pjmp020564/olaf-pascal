# Codebase Cartography for LLM Navigation

A comprehensive map of what structured information can be extracted from a codebase to enable efficient LLM querying and navigation.

---

## 1) What You Already Have

### A) Code Map (tree-sitter based)
```
├── Detailed AST for entire codebase
├── Language-aware parsing
├── Structural elements (classes, methods, functions, imports)
└── Relationships within files
```
**LLM Use**: Fine-grained code navigation, understanding code structure

### B) Code Index (signatures)
```
├── All function/method signatures
├── Class definitions
├── Type information
└── Filtered from Code Map
```
**LLM Use**: Quick lookup of "what exists", API surface understanding

### C) Folder Structure
```
├── Directory tree (names only)
├── Module boundaries
└── Package organization
```
**LLM Use**: Navigate to relevant areas, understand organization

### D) Structural Files Inventory
```
├── package.json, pom.xml, build.gradle
├── Dockerfile, docker-compose.yml
├── Configuration files (.env, application.yml)
└── CI/CD definitions (.github/workflows, Jenkinsfile)
```
**LLM Use**: Understand build system, dependencies, deployment

### E) Hotspots
```
├── Git change frequency
├── Maintainability index
├── Complexity metrics
└── Risk indicators
```
**LLM Use**: Focus attention on high-risk/high-change areas

---

## 2) What You Could Add (You Listed)

### A) API List & Signatures
```
├── REST endpoints (path, method, params, response)
├── GraphQL schema
├── gRPC service definitions
├── Message queues (topics, schemas)
└── External service integrations
```
**Extraction**: Parse controllers/routes, OpenAPI specs, proto files

### B) LSP-Based Semantic Indexing
```
├── Go-to-definition relationships
├── Find-all-references
├── Type hierarchy
├── Symbol resolution
└── Workspace symbols
```
**Difficulty**: Requires running LSP server per language, managing state
**Value**: High - gives "true" semantic understanding

### C) DFD (Data Flow Diagrams) Level 2
```
├── System context (Level 0)
├── Major processes (Level 1)
├── Detailed processes (Level 2)
├── Data stores
└── External entities
```
**LLM Use**: Understand "how data flows" without reading code

### D) Architectural Documents
```
├── Component diagrams
├── Deployment diagrams
├── Sequence diagrams (key flows)
├── Domain model
└── Bounded contexts
```
**Generation**: LLM-assisted from code analysis + conventions

### E) Per-Class/Method Redoc
```
├── Purpose summary
├── Parameters explained
├── Return value semantics
├── Side effects
├── Usage examples
```
**Concern**: May be as large as codebase itself
**Alternative**: Generate on-demand, cache popular ones

### F) Git PR Analysis (Good/Bad Code)
```
├── PR review comments (what gets flagged)
├── Reverted commits (what broke)
├── Long-lived PRs (what's hard to review)
├── Bug-fix commits (what needed fixing)
└── Patterns of problematic code
```
**LLM Use**: Learn "what NOT to do" from history

### G) Orthogonal Defect Classification (ODC)
```
├── Defect types (function, interface, logic, etc.)
├── Defect triggers (what caused discovery)
├── Defect sources (which modules)
├── Defect ages (how long before found)
└── Correlation with code areas
```
**LLM Use**: Predict where bugs likely exist, prioritize review

---

## 3) Additional Cartography Layers (New Ideas)

### A) **Dependency Graph (Multi-Level)**

```
LEVEL 1: External Dependencies
├── Third-party libraries (versions, vulnerabilities)
├── Transitive dependencies
├── License information
└── Update urgency (CVEs, deprecations)

LEVEL 2: Internal Module Dependencies
├── Module → Module relationships
├── Circular dependency detection
├── Coupling metrics
└── Suggested module boundaries

LEVEL 3: Class/File Dependencies
├── Import graph
├── Inheritance hierarchy
├── Composition relationships
└── Interface implementations
```
**Extraction**: Package managers + static analysis
**LLM Use**: Impact analysis, "if I change X, what breaks?"

### B) **Call Graph (Static + Heuristic)**

```
├── Direct calls (function A calls function B)
├── Indirect calls (via interface/abstract)
├── Event-driven calls (listeners, callbacks)
├── Framework-mediated calls (DI, AOP)
├── Confidence scores for uncertain paths
└── Entry points (main, handlers, endpoints)
```
**Extraction**: tree-sitter + pattern matching for frameworks
**LLM Use**: Trace execution paths, find dead code

### C) **Configuration Map**

```
├── Environment variables (used where)
├── Feature flags (affects which code)
├── Config files → Code mapping
├── Secrets references (not values!)
├── Runtime switches
└── A/B test boundaries
```
**Extraction**: Parse config files, grep for env vars, analyze conditionals
**LLM Use**: Understand "hidden" behavior switches

### D) **Test Coverage Map**

```
├── Tested vs untested code
├── Test types per area (unit, integration, e2e)
├── Mock boundaries (what's faked)
├── Test quality metrics
├── Flaky test identification
└── Coverage trends over time
```
**Extraction**: Coverage tools, test framework analysis
**LLM Use**: Know what's "safe" to change vs risky

### E) **Domain Vocabulary / Glossary**

```
├── Business terms → Code mapping
├── Ubiquitous language (DDD)
├── Abbreviations expanded
├── Entity relationships (domain model)
└── User roles and permissions model
```
**Extraction**: Comments, naming conventions, LLM inference
**LLM Use**: Translate business questions to code locations

### F) **Change Impact Zones**

```
├── Blast radius per module
├── Shared state locations
├── Database schema dependencies
├── API contract consumers
├── Downstream service dependencies
└── Cache invalidation paths
```
**Extraction**: Dependency graph + deployment config + API specs
**LLM Use**: Predict impact of proposed changes

### G) **Ownership & Knowledge Map**

```
├── Git blame aggregated by area
├── CODEOWNERS file
├── PR review patterns (who reviews what)
├── Expertise areas (who knows what)
├── Bus factor per module
└── Recent activity by area
```
**Extraction**: Git history analysis
**LLM Use**: Know who to consult, identify knowledge gaps

### H) **Error & Exception Map**

```
├── Exception types defined
├── Error handling patterns
├── Try-catch boundaries
├── Error propagation paths
├── Logging locations
├── Monitoring hooks
└── Alert definitions
```
**Extraction**: AST analysis for error handling
**LLM Use**: Understand failure modes, improve error handling

### I) **Data Schema Map**

```
├── Database schemas (tables, columns, types)
├── ORM entity mappings
├── Data transfer objects (DTOs)
├── Validation rules
├── Data transformations
├── Migration history
└── Data lineage (where data comes from/goes)
```
**Extraction**: Schema files, ORM models, migration files
**LLM Use**: Understand data model, find data inconsistencies

### J) **Security Surface Map**

```
├── Authentication boundaries
├── Authorization checks (where, how)
├── Input validation points
├── Sensitive data locations
├── External API calls (attack surface)
├── Cryptographic usage
└── Audit logging points
```
**Extraction**: Pattern matching + security-focused AST analysis
**LLM Use**: Security review, vulnerability assessment

### K) **Performance Profile Map**

```
├── Database query locations
├── N+1 query patterns
├── Caching layers
├── Async/sync boundaries
├── Resource-intensive operations
├── Pagination patterns
├── Rate limiting
└── Known bottlenecks (from APM)
```
**Extraction**: AST patterns + APM data if available
**LLM Use**: Performance optimization, scaling decisions

### L) **Framework Convention Map**

```
├── Framework-specific patterns detected
├── Convention deviations
├── Magic methods/decorators
├── Auto-wired dependencies
├── Generated code boundaries
└── Framework version constraints
```
**Extraction**: Framework-aware analysis
**LLM Use**: Understand "invisible" behavior from conventions

---

## 4) Optimal Structure for LLM Querying

### A) **Layered Index Architecture**

```
┌─────────────────────────────────────────────────────────────┐
│ LAYER 0: Quick Facts (always in context)                    │
├─────────────────────────────────────────────────────────────┤
│ - Project name, primary language, framework                 │
│ - Module count, file count, LOC                             │
│ - Key entry points                                          │
│ - Top 5 hotspots                                            │
│ - Architecture style (monolith, microservices, etc.)        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ LAYER 1: Navigation Index (queryable)                       │
├─────────────────────────────────────────────────────────────┤
│ - Module → Files mapping                                    │
│ - API endpoint → Handler mapping                            │
│ - Feature → Code locations                                  │
│ - Entity → CRUD locations                                   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ LAYER 2: Relationship Graphs (traversable)                  │
├─────────────────────────────────────────────────────────────┤
│ - Dependency graph                                          │
│ - Call graph                                                │
│ - Data flow graph                                           │
│ - Inheritance hierarchy                                     │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ LAYER 3: Detailed Content (on-demand)                       │
├─────────────────────────────────────────────────────────────┤
│ - Full file contents                                        │
│ - Generated documentation                                   │
│ - Test details                                              │
│ - Historical context                                        │
└─────────────────────────────────────────────────────────────┘
```

### B) **Query Patterns to Support**

```
NAVIGATION QUERIES:
├── "Where is [feature] implemented?"
├── "What files are in [module]?"
├── "Show me [endpoint] handler"
└── "Find [entity] CRUD operations"

RELATIONSHIP QUERIES:
├── "What depends on [module]?"
├── "What calls [function]?"
├── "What data flows through [component]?"
├── "What would break if I change [file]?"

ANALYSIS QUERIES:
├── "What are the riskiest areas?"
├── "Where are security concerns?"
├── "What lacks test coverage?"
├── "Where do bugs cluster?"

CONTEXT QUERIES:
├── "Why does [code] exist?"
├── "What's the history of [file]?"
├── "Who knows about [module]?"
├── "What tickets relate to [area]?"
```

### C) **Index Storage Format**

```
Recommended: Multiple specialized indices

1. SUMMARY.json
   - Quick facts, always loadable
   - <1KB

2. NAVIGATION.json
   - Module/file/endpoint mappings
   - 10-100KB depending on codebase

3. GRAPHS/
   ├── dependencies.json (module level)
   ├── calls.json (function level, may be large)
   ├── data-flow.json
   └── inheritance.json

4. INVENTORIES/
   ├── apis.json
   ├── entities.json
   ├── configs.json
   ├── tests.json
   └── security.json

5. METRICS/
   ├── hotspots.json
   ├── coverage.json
   ├── complexity.json
   └── churn.json

6. DOCUMENTATION/
   ├── architecture.md (LLM-generated)
   ├── module-summaries/
   └── glossary.json
```

---

## 5) Priority Ranking for Implementation

### **Must Have (High ROI)**
1. **Dependency Graph** - Critical for impact analysis
2. **API Inventory** - Essential for understanding interfaces
3. **Call Graph (static)** - Trace execution paths
4. **Domain Glossary** - Bridge business ↔ code

### **Should Have (Medium ROI)**
5. **Configuration Map** - Understand hidden switches
6. **Test Coverage Map** - Know what's safe to change
7. **Error Handling Map** - Understand failure modes
8. **Ownership Map** - Know who to consult

### **Nice to Have (Lower ROI)**
9. **Data Schema Map** - Helpful but often in ORM
10. **Performance Profile** - Useful but needs APM
11. **Security Surface** - Important but specialized
12. **ODC Classification** - Valuable but complex to build

---

## 6) Generation Pipeline

```
PHASE 1: Static Extraction (deterministic)
┌─────────────────────────────────────────────────────────────┐
│ tree-sitter → AST → Code Map → Code Index                  │
│ git log → Change Frequency → Hotspots                      │
│ package files → Dependency Graph (external)                │
│ folder structure → Module Map                              │
└─────────────────────────────────────────────────────────────┘

PHASE 2: Pattern Recognition (heuristic)
┌─────────────────────────────────────────────────────────────┐
│ Controller patterns → API Inventory                        │
│ ORM patterns → Entity Map                                  │
│ Test patterns → Coverage Map                               │
│ Config patterns → Configuration Map                        │
└─────────────────────────────────────────────────────────────┘

PHASE 3: Semantic Analysis (LSP-based, optional)
┌─────────────────────────────────────────────────────────────┐
│ LSP references → True Call Graph                           │
│ LSP definitions → Type Resolution                          │
│ LSP symbols → Complete Symbol Index                        │
└─────────────────────────────────────────────────────────────┘

PHASE 4: LLM-Augmented (inference)
┌─────────────────────────────────────────────────────────────┐
│ Code + Structure → Architecture Document                   │
│ Names + Context → Domain Glossary                          │
│ Patterns + History → Risk Assessment                       │
│ Comments + Code → Module Summaries                         │
└─────────────────────────────────────────────────────────────┘

PHASE 5: Historical Analysis (git-based)
┌─────────────────────────────────────────────────────────────┐
│ Commits + PRs → Ownership Map                              │
│ Bug fixes → Defect Patterns                                │
│ Reverts → Problem Areas                                    │
│ Reviews → Quality Indicators                               │
└─────────────────────────────────────────────────────────────┘
```

---

## 7) Addressing Static Analysis Limitations

### Known Blind Spots

```
RUNTIME BEHAVIOR:
├── Dependency Injection resolution
├── Reflection calls
├── Dynamic dispatch
├── Plugin loading
├── Config-driven branching

WORKAROUNDS:
├── Framework-specific analyzers (Spring, Angular, etc.)
├── Pattern matching for common DI patterns
├── "Probable" relationships with confidence scores
├── Require build for full resolution (optional phase)
├── Flag uncertainty explicitly in indices
```

### Uncertainty Markers

```json
{
  "relationship": "calls",
  "from": "UserService.process",
  "to": "Handler.handle",
  "confidence": "low",
  "reason": "interface_dispatch",
  "candidates": ["HandlerA.handle", "HandlerB.handle"],
  "resolution_hint": "Check DI config or runtime trace"
}
```

---

## 8) Summary: Complete Cartography Checklist

### Structure
- [ ] Folder structure (names only)
- [ ] Module boundaries
- [ ] File classification (source, test, config, docs)
- [ ] Structural files inventory

### Code Intelligence
- [ ] Code map (tree-sitter AST)
- [ ] Code index (signatures)
- [ ] API inventory
- [ ] Entity/model inventory
- [ ] Call graph (static + heuristic)
- [ ] Dependency graph (internal + external)
- [ ] Inheritance/interface hierarchy

### Quality & Risk
- [ ] Hotspots (churn + complexity)
- [ ] Test coverage map
- [ ] Maintainability metrics
- [ ] Security surface map
- [ ] Error handling map

### Configuration & Data
- [ ] Configuration map
- [ ] Data schema map
- [ ] Environment variables index
- [ ] Feature flags inventory

### Documentation
- [ ] Architecture document (LLM-generated)
- [ ] Module summaries
- [ ] Domain glossary
- [ ] DFD diagrams

### History & Ownership
- [ ] Ownership map
- [ ] Change history summary
- [ ] Bug pattern analysis
- [ ] PR review patterns
- [ ] ODC classification (if feasible)

---

This cartography provides the LLM with a "map of the territory" so it can navigate efficiently without having to rediscover structure each time. The key is **layered access**: quick facts always available, detailed content on-demand.
