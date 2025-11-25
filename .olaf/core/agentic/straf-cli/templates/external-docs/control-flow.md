# Control Flow Diagrams

## Application Initialization Flow

```mermaid
flowchart TD
    Start([Application Start]) --> LoadEnv[Load .env Configuration]
    LoadEnv --> InitServer[Initialize Express Server]
    InitServer --> CheckEnv{Valid Environment?}
    CheckEnv -->|No| ThrowError[Throw UnknownConfigurationException]
    CheckEnv -->|Yes| InitDB[Initialize Database Connections]
    
    InitDB --> ConnectSSP[Connect to SSP Entities DB]
    InitDB --> ConnectPromo[Connect to Promotion DB]
    
    ConnectSSP --> SyncDB{Sync Database?}
    SyncDB -->|test/dev| SyncSchema[Sync Sequelize Schema]
    SyncDB -->|production| SkipSync[Skip Sync]
    
    SyncSchema --> LoadModels[Load ORM Models]
    SkipSync --> LoadModels
    
    LoadModels --> LoadServices[Discover and Load Services]
    LoadServices --> InitServices{Service Has init?}
    InitServices -->|Yes| CallInit[Call service.init]
    InitServices -->|No| SkipInit[Skip Initialization]
    
    CallInit --> SetupMiddleware[Setup Express Middleware]
    SkipInit --> SetupMiddleware
    
    SetupMiddleware --> RegisterRoutes[Auto-discover and Register Routes]
    RegisterRoutes --> SetupErrorHandler[Setup Error Middleware]
    SetupErrorHandler --> StartListener[Start HTTP Listener]
    StartListener --> Ready([Server Ready])
    
    ThrowError --> Exit([Process Exit])
    
    style Start fill:#1a1a2d,stroke:#fff,color:#fff
    style LoadEnv fill:#2d2d2d,stroke:#fff,color:#fff
    style InitServer fill:#2d2d2d,stroke:#fff,color:#fff
    style CheckEnv fill:#4d4d1a,stroke:#fff,color:#fff
    style ThrowError fill:#4d1a1a,stroke:#fff,color:#fff
    style InitDB fill:#2d2d2d,stroke:#fff,color:#fff
    style ConnectSSP fill:#2d2d2d,stroke:#fff,color:#fff
    style ConnectPromo fill:#2d2d2d,stroke:#fff,color:#fff
    style SyncDB fill:#4d4d1a,stroke:#fff,color:#fff
    style SyncSchema fill:#2d2d2d,stroke:#fff,color:#fff
    style SkipSync fill:#2d2d2d,stroke:#fff,color:#fff
    style LoadModels fill:#2d2d2d,stroke:#fff,color:#fff
    style LoadServices fill:#2d2d2d,stroke:#fff,color:#fff
    style InitServices fill:#4d4d1a,stroke:#fff,color:#fff
    style CallInit fill:#2d2d2d,stroke:#fff,color:#fff
    style SkipInit fill:#2d2d2d,stroke:#fff,color:#fff
    style SetupMiddleware fill:#2d2d2d,stroke:#fff,color:#fff
    style RegisterRoutes fill:#2d2d2d,stroke:#fff,color:#fff
    style SetupErrorHandler fill:#2d2d2d,stroke:#fff,color:#fff
    style StartListener fill:#2d2d2d,stroke:#fff,color:#fff
    style Ready fill:#1a4d1a,stroke:#fff,color:#fff
    style Exit fill:#4d1a1a,stroke:#fff,color:#fff
```

## Request Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant Morgan as Morgan Logger
    participant Auth as Authentication MW
    participant Controller
    participant Service
    participant ORM as Sequelize ORM
    participant DB as Database
    participant ErrorMW as Error Middleware
    
    Client->>Morgan: HTTP Request
    Morgan->>Morgan: Log request details
    Morgan->>Auth: Forward request
    
    Auth->>Auth: Extract JWT from header
    alt Valid JWT
        Auth->>Auth: Decode and verify token
        Auth->>Controller: Attach user to req.user
    else Invalid/Missing JWT
        Auth->>ErrorMW: Throw UnauthorizedException
        ErrorMW-->>Client: 401 Unauthorized
    end
    
    Controller->>Controller: Validate request params
    alt Invalid params
        Controller->>ErrorMW: Throw BadParamException
        ErrorMW-->>Client: 400 Bad Request
    end
    
    Controller->>Service: Call business logic
    Service->>Service: Apply business rules
    Service->>ORM: Query/mutate data
    ORM->>DB: Execute SQL
    DB-->>ORM: Result set
    ORM-->>Service: Model instances
    
    alt Service error
        Service->>ErrorMW: Throw domain exception
        ErrorMW->>ErrorMW: Log error
        ErrorMW-->>Client: Error response
    end
    
    Service-->>Controller: Business result
    Controller->>Controller: Serialize response
    Controller-->>Client: JSON response
```

## Component Creation Flow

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
    
    style Start fill:#1a1a2d,stroke:#fff,color:#fff
    style ValidateAuth fill:#4d4d1a,stroke:#fff,color:#fff
    style Return401 fill:#4d1a1a,stroke:#fff,color:#fff
    style CheckPermission fill:#4d4d1a,stroke:#fff,color:#fff
    style Return403 fill:#4d1a1a,stroke:#fff,color:#fff
    style ExtractPayload fill:#2d2d2d,stroke:#fff,color:#fff
    style ValidateInputs fill:#2d2d2d,stroke:#fff,color:#fff
    style CheckDuplicate fill:#4d4d1a,stroke:#fff,color:#fff
    style Return409 fill:#4d1a1a,stroke:#fff,color:#fff
    style ValidateOwner fill:#4d4d1a,stroke:#fff,color:#fff
    style Return400 fill:#4d1a1a,stroke:#fff,color:#fff
    style ValidateRepo fill:#4d4d1a,stroke:#fff,color:#fff
    style Return400B fill:#4d1a1a,stroke:#fff,color:#fff
    style StartTx fill:#2d2d2d,stroke:#fff,color:#fff
    style CreateComponent fill:#2d2d2d,stroke:#fff,color:#fff
    style CreateRepo fill:#2d2d2d,stroke:#fff,color:#fff
    style SetPackages fill:#4d4d1a,stroke:#fff,color:#fff
    style LinkPackages fill:#2d2d2d,stroke:#fff,color:#fff
    style SkipPackages fill:#2d2d2d,stroke:#fff,color:#fff
    style CreateHistory fill:#2d2d2d,stroke:#fff,color:#fff
    style CommitTx fill:#2d2d2d,stroke:#fff,color:#fff
    style InvalidateCache fill:#2d2d2d,stroke:#fff,color:#fff
    style SerializeResponse fill:#2d2d2d,stroke:#fff,color:#fff
    style Return201 fill:#1a4d1a,stroke:#fff,color:#fff
    style End fill:#1a1a2d,stroke:#fff,color:#fff
```

## Package Dependency Update Flow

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

## Authentication Flow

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

## Status Change Workflow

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

## Cache Invalidation Flow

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

## Error Handling Flow

```mermaid
flowchart TD
    Start([Error Thrown]) --> CatchError[Error Middleware Catches]
    CatchError --> LogError[Log Error Details]
    
    LogError --> IdentifyType{Error Type?}
    
    IdentifyType -->|ValidationError| Set400[Set Status 400]
    IdentifyType -->|NotFoundException| Set404[Set Status 404]
    IdentifyType -->|UnauthorizedException| Set401[Set Status 401]
    IdentifyType -->|InternalError| Set500[Set Status 500]
    IdentifyType -->|SequelizeError| ParseSequelize[Parse Sequelize Error]
    IdentifyType -->|Unknown| Set500B[Set Status 500]
    
    ParseSequelize --> CheckConstraint{Constraint Violation?}
    CheckConstraint -->|Yes| Set409[Set Status 409]
    CheckConstraint -->|No| Set500C[Set Status 500]
    
    Set400 --> FormatResponse[Format Error Response]
    Set404 --> FormatResponse
    Set401 --> FormatResponse
    Set500 --> FormatResponse
    Set409 --> FormatResponse
    Set500B --> FormatResponse
    Set500C --> FormatResponse
    
    FormatResponse --> IncludeStack{Development Mode?}
    IncludeStack -->|Yes| AddStack[Include Stack Trace]
    IncludeStack -->|No| OmitStack[Omit Stack Trace]
    
    AddStack --> SendResponse[Send JSON Response]
    OmitStack --> SendResponse
    
    SendResponse --> End([End])
```

## Service Initialization Flow

```mermaid
flowchart TD
    Start([Load Services]) --> ScanDirectory[Scan services/ Directory]
    ScanDirectory --> FilterFiles{File Matches *.service.js?}
    
    FilterFiles -->|No| SkipFile[Skip File]
    FilterFiles -->|Yes| RequireModule[Require Module]
    
    RequireModule --> ExtractExports[Extract Exported Instance]
    ExtractExports --> CheckInit{Implements HasInit?}
    
    CheckInit -->|Yes| CallInit[Call async init Method]
    CheckInit -->|No| SkipInit[Skip Initialization]
    
    CallInit --> InitSuccess{Init Successful?}
    InitSuccess -->|No| LogError[Log Error and Exit]
    InitSuccess -->|Yes| AddToMap[Add to Services Map]
    
    SkipInit --> AddToMap
    AddToMap --> MoreFiles{More Files?}
    
    MoreFiles -->|Yes| FilterFiles
    MoreFiles -->|No| LogSummary[Log Loaded Services Count]
    
    SkipFile --> MoreFiles
    LogError --> Exit([Process Exit])
    LogSummary --> ReturnMap[Return Services Map]
    ReturnMap --> End([End])
```

## History Tracking Flow

```mermaid
sequenceDiagram
    participant Controller
    participant Service
    participant HistoryService
    participant Database
    
    Controller->>Service: Update Entity Request
    Service->>Database: Fetch Current State
    Database-->>Service: Current Entity Data
    
    Service->>Service: Apply Modifications
    Service->>Service: Detect Changes
    
    alt Changes Detected
        Service->>HistoryService: Create History Entry
        HistoryService->>HistoryService: Serialize Before State
        HistoryService->>HistoryService: Serialize After State
        HistoryService->>HistoryService: Calculate Diff
        
        HistoryService->>Database: Insert History Record
        Note over HistoryService,Database: Includes: user, timestamp,<br/>before/after snapshots
        
        Database-->>HistoryService: History ID
        HistoryService-->>Service: History Created
    else No Changes
        Service->>Service: Skip History Creation
    end
    
    Service->>Database: Update Entity
    Database-->>Service: Updated Entity
    Service-->>Controller: Success Response
```

## Route Discovery and Registration

```mermaid
flowchart TD
    Start([Load Routes]) --> ScanDir[Scan routes/ Directory]
    ScanDir --> FilterRoutes{File Matches *.route.js?}
    
    FilterRoutes -->|No| SkipFile[Skip File]
    FilterRoutes -->|Yes| RequireRoute[Require Route Module]
    
    RequireRoute --> ExtractExports[Extract loadOnRoute & router]
    ExtractExports --> ValidateExports{Valid Exports?}
    
    ValidateExports -->|No| LogError[Log Error and Exit]
    ValidateExports -->|Yes| MountRouter[app.use(loadOnRoute, router)]
    
    MountRouter --> LogSuccess[Log Router Mounted]
    LogSuccess --> MoreFiles{More Files?}
    
    MoreFiles -->|Yes| FilterRoutes
    MoreFiles -->|No| Complete[Route Loading Complete]
    
    SkipFile --> MoreFiles
    LogError --> Exit([Process Exit])
    Complete --> End([End])
```
