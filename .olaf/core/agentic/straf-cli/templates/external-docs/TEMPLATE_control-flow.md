# Control Flow Documentation

**INSTRUCTIONS**: Generate MANY small, focused Mermaid diagrams for ALL major flows found in the code.
Each diagram must show actual class/function names from the code.

**CRITICAL DIAGRAM RULES**:
- DO NOT add theme configuration (%%{init: {...}}%%) to any Mermaid diagram
- DO NOT add custom colors, styling, or themeVariables  
- Use ONLY default Mermaid syntax without any styling directives
- Keep all diagrams simple, clean, and readable with default black-on-white appearance

Use clean, simple black-on-white styling - DO NOT add dark color styles.
Create separate diagrams for:
- Application initialization
- User authentication
- CRUD operations (Create, Read, Update, Delete)
- Search/Filter operations
- Export/Import operations
- Background jobs/tasks
- Error handling flows
- Cache management
- Session management

Follow the example format below for consistency.

## Application Initialization Flow

{{INIT_DESCRIPTION}}

**Generate a sequence diagram showing application initialization**:

```mermaid
sequenceDiagram
    participant Main as index.js
    participant Server as server.js
    participant DB as Database
    participant Services as Service Loader
    participant Cache as Redis
    
    Main->>Server: Start application
    Server->>DB: Initialize connection pool
    DB-->>Server: Connection established
    Server->>Services: Load all services
    Services->>Services: Scan services directory
    Services->>Services: Initialize each service
    Services-->>Server: Services ready
    Server->>Cache: Connect to Redis
    Cache-->>Server: Cache ready
    Server->>Server: Setup middleware pipeline
    Server->>Server: Register routes
    Server-->>Main: Server listening on port
```

**Key Steps**:
{{INIT_STEPS}}

**Source**: {{INIT_SOURCE}}

---

## Request Processing Flow

{{REQUEST_PROCESSING_DESCRIPTION}}

**Generate a sequence diagram showing request processing**:

```mermaid
sequenceDiagram
    participant Client
    participant Express as Express Server
    participant Auth as Auth Middleware
    participant Controller
    participant Service
    participant DB as Database
    participant Cache as Redis
    
    Client->>Express: HTTP Request
    Express->>Auth: Validate JWT
    Auth->>Auth: Verify token signature
    Auth->>Auth: Check expiration
    Auth-->>Express: User context
    Express->>Controller: Route to handler
    Controller->>Cache: Check cache
    Cache-->>Controller: Cache miss
    Controller->>Service: Business logic
    Service->>DB: Query data
    DB-->>Service: Result set
    Service->>Service: Transform data
    Service-->>Controller: Processed data
    Controller->>Cache: Store in cache
    Controller-->>Express: JSON response
    Express-->>Client: HTTP 200 + data
```

**Source**: {{REQUEST_PROCESSING_SOURCE}}

---

{{#EACH_FLOW}}
## {{FLOW_TITLE}}

{{FLOW_DESCRIPTION}}

**Generate a diagram for this flow**:

**Key Steps**:
{{FLOW_STEPS}}

**Source**: {{FLOW_SOURCE}}

**EXAMPLE - Component Creation Flow** (flowchart format):
```mermaid
flowchart TD
    Start([POST /api/components]) --> ValidateAuth{Authenticated?}
    ValidateAuth -->|No| Return401[Return 401 Unauthorized]
    ValidateAuth -->|Yes| CheckPermission{Read-write Access?}
    
    CheckPermission -->|No| Return403[Return 403 Forbidden]
    CheckPermission -->|Yes| ExtractPayload[Extract Component Data]
    
    ExtractPayload --> ValidateInputs[Validate Required Fields]
    ValidateInputs --> CheckDuplicate{Component Exists?}
    
    CheckDuplicate -->|Yes| Return409[Return 409 Conflict]
    CheckDuplicate -->|No| ValidateOwner{Owner Exists?}
    
    ValidateOwner -->|No| Return400[Return 400 Bad Request]
    ValidateOwner -->|Yes| ValidateRepo{Repository Valid?}
    
    ValidateRepo -->|No| Return400B[Return 400 Bad Request]
    ValidateRepo -->|Yes| StartTx[Begin Database Transaction]
    
    StartTx --> CreateComponent[Create Component Record]
    CreateComponent --> CreateRepo[Create Repository Record]
    CreateRepo --> SetPackages{Packages Provided?}
    
    SetPackages -->|Yes| LinkPackages[Link Package Associations]
    SetPackages -->|No| SkipPackages[Skip Package Linking]
    
    LinkPackages --> CreateHistory[Create History Entry]
    SkipPackages --> CreateHistory
    
    CreateHistory --> CommitTx[Commit Transaction]
    CommitTx --> InvalidateCache[Invalidate Related Caches]
    InvalidateCache --> SerializeResponse[Serialize Component to JSON]
    SerializeResponse --> Return201[Return 201 Created]
    
    Return401 --> End([End])
    Return403 --> End
    Return409 --> End
    Return400 --> End
    Return400B --> End
    Return201 --> End
```

**EXAMPLE - Authentication Flow** (flowchart format):
```mermaid
flowchart TD
    Start([Incoming Request]) --> ExtractToken{JWT in Header?}
    
    ExtractToken -->|No| CheckPublic{Public Route?}
    CheckPublic -->|Yes| AllowAccess[Allow Access]
    CheckPublic -->|No| Return401[Return 401 Unauthorized]
    
    ExtractToken -->|Yes| ParseToken[Parse JWT Token]
    ParseToken --> VerifySignature{Valid Signature?}
    
    VerifySignature -->|No| Return401B[Return 401 Unauthorized]
    VerifySignature -->|Yes| CheckExpiry{Token Expired?}
    
    CheckExpiry -->|Yes| Return401C[Return 401 Unauthorized]
    CheckExpiry -->|No| ExtractUser[Extract User from Payload]
    
    ExtractUser --> AttachUser[Attach User to req.user]
    AttachUser --> CheckPermission{Required Permission?}
    
    CheckPermission -->|None| AllowAccessB[Allow Access]
    CheckPermission -->|Read-only| CheckReadPerm{Has Read Permission?}
    CheckPermission -->|Read-write| CheckWritePerm{Has Write Permission?}
    
    CheckReadPerm -->|Yes| AllowAccessC[Allow Access]
    CheckReadPerm -->|No| Return403[Return 403 Forbidden]
    
    CheckWritePerm -->|Yes| AllowAccessD[Allow Access]
    CheckWritePerm -->|No| Return403B[Return 403 Forbidden]
    
    AllowAccess --> Next[Call Next Middleware]
    AllowAccessB --> Next
    AllowAccessC --> Next
    AllowAccessD --> Next
    
    Return401 --> End([End])
    Return401B --> End
    Return401C --> End
    Return403 --> End
    Return403B --> End
    Next --> End
```

**EXAMPLE - Cache Invalidation Flow** (flowchart format):
```mermaid
flowchart TD
    Start([Data Mutation Event]) --> IdentifyEntity{Entity Type?}
    
    IdentifyEntity -->|Component| InvalidateComponent[Invalidate Component Cache]
    IdentifyEntity -->|Package| InvalidatePackage[Invalidate Package Cache]
    
    InvalidateComponent --> GetComponentKey[Generate Component Cache Key]
    GetComponentKey --> DeleteComponentCache[Delete from Redis]
    DeleteComponentCache --> GetPackages[Get Associated Packages]
    GetPackages --> InvalidatePackages[Invalidate Package Caches]
    
    InvalidatePackage --> GetPackageKey[Generate Package Cache Key]
    GetPackageKey --> DeletePackageCache[Delete from Redis]
    DeletePackageCache --> GetInputAPIs[Get Input API Dependencies]
    GetInputAPIs --> InvalidateInputs[Invalidate Input API Caches]
    InvalidateInputs --> GetClients[Get Package Clients]
    GetClients --> InvalidateClients[Invalidate Client Caches]
    InvalidateClients --> GetParentComponent[Get Parent Component]
    GetParentComponent --> InvalidateParent[Invalidate Parent Cache]
    
    InvalidatePackages --> CheckDependencies{Has Dependencies?}
    InvalidateParent --> CheckDependencies
    
    CheckDependencies -->|Yes| CascadeInvalidation[Cascade to Dependent Entities]
    CheckDependencies -->|No| Complete[Invalidation Complete]
    
    CascadeInvalidation --> Complete
    Complete --> End([End])
```

**EXAMPLE - Package Dependency Update Flow** (flowchart format):
```mermaid
flowchart TD
    Start([Update Package Dependencies]) --> BeginTx[Begin Transaction]
    BeginTx --> FetchPackage[Fetch Package by Name]
    
    FetchPackage --> ExtractChanges[Extract Input APIs & Clients]
    ExtractChanges --> CompareOld{Changes Detected?}
    
    CompareOld -->|No| SkipUpdate[Skip Update]
    CompareOld -->|Yes| ValidateDeps[Validate All Dependencies Exist]
    
    ValidateDeps --> CheckCircular[Check for Circular Dependencies]
    CheckCircular --> HasCycle{Circular Dependency?}
    
    HasCycle -->|Yes| LogCycle[Log Cycle Path]
    HasCycle -->|No| ProceedUpdate[Proceed with Update]
    
    LogCycle --> ProceedUpdate
    ProceedUpdate --> UpdateInputAPIs[Update Input APIs Association]
    UpdateInputAPIs --> UpdateClients[Update Package Clients Association]
    
    UpdateClients --> CreateHistoryEntry[Create History Entry]
    CreateHistoryEntry --> CommitTx[Commit Transaction]
    
    CommitTx --> InvalidatePackageCache[Invalidate Package Cache]
    InvalidatePackageCache --> InvalidateInputCache[Invalidate Input API Caches]
    InvalidateInputCache --> InvalidateClientCache[Invalidate Client Caches]
    InvalidateClientCache --> InvalidateComponentCache[Invalidate Parent Component Cache]
    
    InvalidateComponentCache --> ReturnResult[Return Updated Package + Cycle Info]
    SkipUpdate --> ReturnResult
    
    ReturnResult --> End([End])
```

**EXAMPLE - Status Change Workflow** (state diagram format):
```mermaid
stateDiagram-v2
    [*] --> Draft: Create Component/Package
    
    Draft --> InDevelopment: Start Development
    Draft --> Cancelled: Cancel
    
    InDevelopment --> Testing: Submit for Testing
    InDevelopment --> Draft: Revert to Draft
    
    Testing --> Approved: Tests Pass
    Testing --> InDevelopment: Tests Fail
    
    Approved --> Deployed: Deploy to Production
    Approved --> Testing: Additional Testing
    
    Deployed --> Deprecated: Mark as Deprecated
    Deployed --> Maintenance: Enter Maintenance
    
    Maintenance --> Deployed: Exit Maintenance
    Maintenance --> Deprecated: Deprecate
    
    Deprecated --> [*]: Archive
    Cancelled --> [*]: Archive
    
    note right of Draft
        Initial state for new entities
    end note
    
    note right of Deployed
        Production-ready state
    end note
    
    note right of Deprecated
        No longer recommended for use
    end note
```

{{/EACH_FLOW}}

**Source**: {{FLOW_SOURCE}}

---

{{/EACH_FLOW}}

## Error Handling Flow

{{ERROR_HANDLING_DESCRIPTION}}

```mermaid
sequenceDiagram
{{ERROR_HANDLING_SEQUENCE}}
```

**Source**: {{ERROR_HANDLING_SOURCE}}

---
*All flows documented from actual source code*
