# Architecture Documentation

**CRITICAL DIAGRAM RULES**:
- DO NOT add theme configuration (%%{init: {...}}%%) to any Mermaid diagram
- DO NOT add custom colors, styling, or themeVariables
- Use ONLY default Mermaid syntax without any styling directives
- Keep all diagrams simple, clean, and readable with default black-on-white appearance

## System Design

{{SYSTEM_OVERVIEW}}

**Generate a system architecture diagram** (use clean black-on-white style, NO dark styling):

```mermaid
graph TB
    subgraph "Client Layer"
        A[Angular Frontend]
    end
    
    subgraph "API Layer"
        B[Express.js Server]
        C[Authentication Middleware]
        D[Route Handlers]
        E[Controllers]
    end
    
    subgraph "Business Logic Layer"
        F[Services]
        G[Validation Services]
        H[History Service]
        I[Cache Service]
    end
    
    subgraph "Data Layer"
        J[Sequelize ORM]
        K[(MariaDB - SSP Entities)]
        L[(MariaDB - Promotion DB)]
        M[(Redis Cache)]
    end
    
    A -->|HTTP/REST| B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
    F --> J
    J --> K
    J --> L
    I --> M
```

**CRITICAL**: Generate Mermaid diagrams with **clean, simple styling**. Do NOT add style attributes with dark colors.

## Architectural Patterns

{{ARCHITECTURAL_PATTERNS}}

**EXAMPLE - Layered Architecture Description**:

**Presentation Layer (Frontend)**
- Angular-based single-page application
- Material Design components for consistent UI
- Reactive forms with validation
- Route guards for authentication

**API Layer (Backend)**
- RESTful API endpoints
- JWT-based stateless authentication
- Request validation and sanitization
- Error handling middleware

**Business Logic Layer**
- Service-oriented architecture
- Dependency injection pattern
- Transaction management
- Business rule enforcement

**Data Access Layer**
- ORM abstraction (Sequelize)
- Repository pattern for data access
- Connection pooling
- Query optimization

### Request Flow Diagram

**Generate a detailed request flow diagram for each major feature**:

```mermaid
sequenceDiagram
    participant Client as Browser
    participant Router as Angular Router
    participant Component as Component
    participant Service as HTTP Service
    participant API as Backend API
    participant Business as Business Logic
    participant DB as Database
    
    Client->>Router: Navigate to /components
    Router->>Component: Load Component
    Component->>Service: getComponents()
    Service->>API: GET /api/components
    API->>Business: Validate & Process
    Business->>DB: Query Components
    DB-->>Business: Result Set
    Business-->>API: Formatted Data
    API-->>Service: JSON Response
    Service-->>Component: Observable Data
    Component-->>Client: Render UI
```

**Generate similar diagrams for**: User authentication, Data updates, Search operations, Export workflows

### Service Layer Architecture

**Generate a diagram showing service dependencies**:

```mermaid
graph LR
    A[Component Controller] --> B[Component Service]
    A --> C[History Service]
    A --> D[Cache Service]
    B --> E[Database Layer]
    C --> E
    D --> F[(Redis)]
    B --> D
    C --> D
```

**EXAMPLE - Dependency Injection Code Pattern**:
```javascript
// Service Discovery Pattern
const loadServices = async () => {
  const files = fs.readdirSync('services');
  const servicesMap = {};
  
  for (const file of files) {
    if (isService(file)) {
      const module = require(`./${file}`);
      const instance = Object.values(module)[0];
      
      if (instance instanceof HasInit) {
        await instance.init();
      }
      
      Object.assign(servicesMap, module);
    }
  }
  
  return servicesMap;
};
```

**EXAMPLE - Repository Pattern**:
```javascript
// Model Definition
class SspEntity extends Model {
  static associate(models) {
    // Define associations
  }
}

// Repository Usage
const component = await SspEntity.findOne({
  where: { name: componentName },
  include: [{ model: Package, as: 'packages' }]
});
```

**EXAMPLE - Middleware Pipeline** (numbered list format):

1. **Morgan** - HTTP request logging
2. **Compression** - Response compression
3. **Body Parser** - Request body parsing
4. **Helmet** - Security headers
5. **CORS** - Cross-origin resource sharing
6. **Cookie Parser** - Cookie handling
7. **Authentication** - JWT validation
8. **Route Handlers** - Business logic
9. **Error Middleware** - Centralized error handling

### Middleware Flow Diagram

**Generate a diagram showing middleware execution order**:

```mermaid
graph TD
    A[Incoming Request] --> B[Morgan Logger]
    B --> C[Compression]
    C --> D[Body Parser]
    D --> E[Helmet Security]
    E --> F[CORS Handler]
    F --> G[Cookie Parser]
    G --> H{Auth Required?}
    H -->|Yes| I[JWT Validation]
    H -->|No| J[Route Handler]
    I -->|Valid| J
    I -->|Invalid| K[401 Error]
    J --> L{Success?}
    L -->|Yes| M[Response]
    L -->|No| N[Error Middleware]
    N --> O[Error Response]
    K --> O
```

## Technology Stack Details

{{TECHNOLOGY_DETAILS}}

**EXAMPLE - Backend Technologies Section**:

**Express.js Framework**
- Minimalist web framework
- Middleware-based architecture
- Async/await support
- Route parameter handling

**Sequelize ORM**
- Promise-based ORM
- Model associations (one-to-many, many-to-many)
- Transaction support
- Migration capabilities
- Connection pooling

**Winston Logger**
- Structured logging
- Multiple transports (console, file)
- Log rotation
- Environment-specific configuration

**Redis Caching**
- In-memory data store
- Cache invalidation strategies
- Pub/sub capabilities
- Session storage

**EXAMPLE - Frontend Technologies Section**:

**Angular Framework**
- Component-based architecture
- TypeScript for type safety
- RxJS for reactive programming
- Dependency injection
- Change detection

**Angular Material**
- Pre-built UI components
- Theming support
- Accessibility features
- Responsive design

**Angular Router**
- Client-side routing
- Lazy loading modules
- Route guards
- Navigation lifecycle hooks

## Database Schema

{{DATABASE_SCHEMA_DESCRIPTION}}

**Generate a database ER diagram**:

```mermaid
erDiagram
    COMPONENTS ||--o{ PACKAGES : contains
    PACKAGES }o--o{ APIS : uses
    COMPONENTS ||--o{ HISTORY : tracks
    PACKAGES ||--o{ HISTORY : tracks
    COMPONENTS }o--o{ GROUPS : belongs_to
    
    COMPONENTS {
        int id PK
        string name
        string abbreviation
        string type
        string owner
        string status
        datetime created_at
        datetime last_update
    }
    
    PACKAGES {
        int id PK
        string name
        int parent_component FK
        string version
        datetime created_at
    }
```

### Data Flow Diagrams

**Generate diagrams showing data flow for each major operation**:

**Example - Component Creation Flow**:
```mermaid
graph LR
    A[User Input] --> B[Validation]
    B -->|Valid| C[Create Record]
    B -->|Invalid| D[Error Response]
    C --> E[Update History]
    C --> F[Invalidate Cache]
    E --> G[Success Response]
    F --> G
```

**Generate similar diagrams for**: Update operations, Delete operations, Bulk operations, Data synchronization

### Database Relationship Visualization

**For each major entity, generate a focused relationship diagram**:

**Example - Component Relationships**:
```mermaid
graph TD
    A[Component] -->|has many| B[Packages]
    A -->|has many| C[History Records]
    A -->|belongs to many| D[Groups]
    B -->|references| E[APIs]
    B -->|has many| F[Package History]
```
    PACKAGES ||--o{ HISTORY : tracks
    COMPONENTS }o--o{ GROUPS : belongs_to
    
    COMPONENTS {
        int id PK
        string name
        string abbreviation
        string type
        string owner
        string status
        datetime created_at
        datetime last_update
    }
    
    PACKAGES {
        int id PK
        string name
        int parent_component FK
        string version
        datetime created_at
    }
```

### Key Tables

{{TABLE_DESCRIPTIONS}}

**EXAMPLE FORMAT** (for each major table):

**table_name** (Purpose)
- Description of what this table stores
- Polymorphic/inheritance patterns if applicable
- Soft delete support

**Key Fields:**
- `id` - Primary key description
- `name` - Field description (constraints)
- `type` - Enum/type description
- `foreign_key` - Relationship description
- `created_at` - Timestamp description

**Associations:**
- Entity has many Related (one-to-many)
- Entity belongs to Parent (many-to-one)
- Entity has many Others through Join (many-to-many)

Source: {{DATABASE_SCHEMA_SOURCE}}

## Security Architecture

{{SECURITY_OVERVIEW}}

### Authentication & Authorization

{{AUTH_DETAILS}}

**EXAMPLE - Authentication Flow Diagram**:
```mermaid
sequenceDiagram
    participant Client
    participant API
    participant AuthService
    participant Database
    
    Client->>API: POST /login (credentials)
    API->>AuthService: Validate credentials
    AuthService->>Database: Query user
    Database-->>AuthService: User data
    AuthService->>AuthService: Generate JWT
    AuthService-->>API: JWT token
    API-->>Client: Token + user info
    
    Client->>API: GET /api/components (JWT in header)
    API->>AuthService: Verify JWT
    AuthService-->>API: User context
    API->>API: Check permissions
    API-->>Client: Protected resource
```

### JWT Token Flow

**Generate a diagram showing JWT lifecycle**:

```mermaid
graph TD
    A[User Login] --> B[Validate Credentials]
    B -->|Success| C[Generate JWT]
    C --> D[Sign with Secret]
    D --> E[Set Expiration]
    E --> F[Return Token]
    F --> G[Client Stores Token]
    G --> H[Include in Requests]
    H --> I{Token Valid?}
    I -->|Yes| J[Process Request]
    I -->|Expired| K[Refresh Token]
    I -->|Invalid| L[401 Unauthorized]
    K --> C
```

### Authorization Model

**Generate a diagram showing permission hierarchy**:

```mermaid
graph TD
    A[User Roles] --> B[Admin]
    A --> C[Developer]
    A --> D[Viewer]
    B --> E[All Permissions]
    C --> F[Read/Write]
    C --> G[No Delete]
    D --> H[Read Only]
```

**Authorization Levels**:
{{AUTHORIZATION_LEVELS}}

**EXAMPLE FORMAT**:
- **Read-only Access**: View components/packages, query historical data, export data
- **Read-write Access**: Create/update/delete components, modify dependencies, change status workflows

### Data Security

{{DATA_SECURITY_DETAILS}}

**EXAMPLE - Security Measures**:
1. **JWT Token Validation**: Signature verification, expiration checking, payload validation
2. **Input Sanitization**: SQL injection prevention (via ORM), XSS protection, parameter validation
3. **CORS Configuration**: Allowed origins whitelist, credential handling, header restrictions
4. **Security Headers**: Content Security Policy, X-Frame-Options, X-Content-Type-Options

### Security Layers Diagram

**Generate a diagram showing security layers**:

```mermaid
graph TB
    A[Request] --> B[HTTPS/TLS]
    B --> C[CORS Check]
    C --> D[Security Headers]
    D --> E[Rate Limiting]
    E --> F[Input Validation]
    F --> G[Authentication]
    G --> H[Authorization]
    H --> I[Business Logic]
    I --> J[Data Access]
    J --> K[Response]
```

Source: {{SECURITY_SOURCE}}

## Caching Strategy

{{CACHING_DESCRIPTION}}

### Cache Layers

{{CACHE_LAYERS}}

**EXAMPLE FORMAT** (describe each cache layer):
- **Application Cache (Redis)**: Component metadata, package dependency trees, machine type configurations, user sessions
- **ORM Query Cache**: Frequently accessed database queries
- **HTTP Response Cache**: API response caching with TTL

### Cache Architecture Diagram

**Generate a diagram showing cache layers and data flow**:

```mermaid
graph TD
    A[API Request] --> B{Cache Hit?}
    B -->|Yes| C[Return Cached Data]
    B -->|No| D[Query Database]
    D --> E[Store in Cache]
    E --> F[Return Fresh Data]
    F --> G{TTL Expired?}
    G -->|Yes| H[Invalidate]
    G -->|No| I[Keep in Cache]
```

### Cache Invalidation Flow

**Generate diagrams for cache invalidation strategies**:

```mermaid
graph LR
    A[Data Update] --> B[Write to DB]
    B --> C[Invalidate Cache Key]
    C --> D{Cascade?}
    D -->|Yes| E[Invalidate Related Keys]
    D -->|No| F[Complete]
    E --> F
```

### Cache Layers Visualization

**Generate a multi-tier cache diagram**:

```mermaid
graph TB
    A[Request] --> B[L1: Response Cache]
    B -->|Miss| C[L2: Redis Cache]
    C -->|Miss| D[L3: Database]
    D --> E[Update Caches]
    E --> B
    E --> C
```

### Cache Invalidation

{{CACHE_INVALIDATION}}

**EXAMPLE FORMAT** (explain invalidation strategies):
- Time-based expiration (TTL)
- Event-based invalidation on updates
- Cascade invalidation for related entities

**Cache Key Patterns**:
{{CACHE_KEY_PATTERNS}}

**EXAMPLE FORMAT**:
```javascript
// Component cache key pattern
const componentKey = `c_${componentName}`;

// Package cache key pattern
const packageKey = `p_${packageName}`;

// Dependency tree cache
const depTreeKey = `dep_tree_${componentId}`;
```

Source: {{CACHING_SOURCE}}

## Error Handling

### Error Hierarchy

{{ERROR_HIERARCHY_TREE}}

**EXAMPLE FORMAT** (use this exact structure):
```
Error
├── InternalErrorException
├── BadRequestException
├── NotFoundException
├── UnauthorizedException
├── BadParamException
├── EmptyValueException
├── NullException
├── SequelizeException
└── UnknownConfigurationException
```

Generate ASCII tree diagram showing ALL custom exception classes found in the code.
Source: {{ERROR_CLASSES_SOURCE}}

### Error Flow Diagram

**Generate a diagram showing error handling flow**:

```mermaid
graph TD
    A[Request] --> B[Try Block]
    B -->|Success| C[Return Response]
    B -->|Error| D{Error Type?}
    D -->|Validation| E[400 Bad Request]
    D -->|NotFound| F[404 Not Found]
    D -->|Auth| G[401/403 Unauthorized]
    D -->|Database| H[500 Internal Error]
    D -->|Unknown| I[500 Generic Error]
    E --> J[Error Middleware]
    F --> J
    G --> J
    H --> J
    I --> J
    J --> K[Log Error]
    K --> L[Format Response]
    L --> M[Return to Client]
```

### Error Response Format

{{ERROR_RESPONSE_JSON_EXAMPLE}}

**EXAMPLE FORMAT** (use this exact structure):
```json
{
  "error": {
    "name": "NotFoundException",
    "message": "Component with abbreviation XYZ was not found",
    "status": 404,
    "timestamp": "2025-10-22T20:53:00Z"
  }
}
```

Provide actual error response JSON structure from error handling middleware.
Include: error name, message format, HTTP status code, timestamp.
Source: {{ERROR_MIDDLEWARE_SOURCE}}

### Exception Handling Chain

**Generate a diagram showing exception propagation**:

```mermaid
graph LR
    A[Controller] -->|throws| B[Service Layer]
    B -->|throws| C[Data Layer]
    C -->|catch| D[Error Middleware]
    D --> E[Logger]
    D --> F[Response Formatter]
    F --> G[Client]
    E --> H[Error Logs]
```

## Performance Optimization

{{PERFORMANCE_STRATEGIES}}

### Database Optimization

{{DB_OPTIMIZATION}}

**EXAMPLE FORMAT**:

1. **Connection Pooling**
   - Min/max pool sizes per environment
   - Connection timeout configuration
   - Idle connection eviction

2. **Query Optimization**
   - Eager loading for associations
   - Index usage on foreign keys
   - Query result pagination

3. **Transaction Management**
   - Atomic operations for complex updates
   - Rollback on errors
   - Isolation level configuration

### Database Connection Pool Diagram

**Generate a diagram showing connection pool management**:

```mermaid
graph TD
    A[Application] --> B{Pool Available?}
    B -->|Yes| C[Acquire Connection]
    B -->|No| D[Wait in Queue]
    D --> E{Timeout?}
    E -->|No| B
    E -->|Yes| F[Error]
    C --> G[Execute Query]
    G --> H[Release Connection]
    H --> I[Return to Pool]
```

### Query Optimization Flow

**Generate a diagram showing query optimization strategy**:

```mermaid
graph LR
    A[Query Request] --> B{Cached?}
    B -->|Yes| C[Return Cache]
    B -->|No| D{Eager Load?}
    D -->|Yes| E[Join Query]
    D -->|No| F[Simple Query]
    E --> G[Execute]
    F --> G
    G --> H[Cache Result]
    H --> I[Return Data]
```

Source: {{DB_OPTIMIZATION_SOURCE}}

### API Optimization

{{API_OPTIMIZATION}}

**EXAMPLE FORMAT**:

1. **Response Compression**
   - Gzip compression for large payloads
   - Threshold-based activation

2. **Async Processing**
   - Non-blocking I/O operations
   - Promise-based flow control
   - Parallel query execution

3. **Caching**
   - Redis for frequently accessed data
   - Cache warming strategies
   - Stale-while-revalidate pattern

### API Request Optimization Diagram

**Generate a diagram showing API optimization layers**:

```mermaid
graph TD
    A[API Request] --> B[Response Cache Check]
    B -->|Hit| C[Return Cached]
    B -->|Miss| D[Compression Middleware]
    D --> E[Parallel Data Fetching]
    E --> F[Aggregate Results]
    F --> G[Compress Response]
    G --> H[Cache Response]
    H --> I[Return to Client]
```

### Performance Monitoring Flow

**Generate a diagram showing performance monitoring**:

```mermaid
graph LR
    A[Request] --> B[Start Timer]
    B --> C[Process Request]
    C --> D[End Timer]
    D --> E[Log Metrics]
    E --> F{Threshold Exceeded?}
    F -->|Yes| G[Alert]
    F -->|No| H[Continue]
```

Source: {{API_OPTIMIZATION_SOURCE}}

## Scalability Considerations

{{SCALABILITY_APPROACH}}

### Horizontal Scaling Diagram

**Generate a diagram showing horizontal scaling**:

```mermaid
graph TB
    A[Load Balancer] --> B[Instance 1]
    A --> C[Instance 2]
    A --> D[Instance 3]
    B --> E[(Shared Database)]
    C --> E
    D --> E
    B --> F[(Shared Cache)]
    C --> F
    D --> F
```

## Deployment Architecture

{{DEPLOYMENT_DESCRIPTION}}

### Container Architecture

{{CONTAINER_DETAILS}}

**EXAMPLE - Multi-stage Dockerfile**:
```dockerfile
# Multi-stage build
FROM node:14 AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --production

FROM node:14-alpine
COPY --from=builder /app/node_modules ./node_modules
COPY . .
CMD ["node", "index.js"]
```

### Deployment Flow Diagram

**Generate a diagram showing the deployment pipeline**:

```mermaid
graph LR
    A[Git Push] --> B[CI Trigger]
    B --> C[Build Image]
    C --> D[Run Tests]
    D -->|Pass| E[Push to Registry]
    D -->|Fail| F[Notify Team]
    E --> G[Deploy to Staging]
    G --> H[Integration Tests]
    H -->|Pass| I[Deploy to Production]
    H -->|Fail| F
```

### Kubernetes Architecture

**Generate a diagram showing Kubernetes components**:

```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        A[Ingress Controller]
        A --> B[Service]
        B --> C[Pod 1]
        B --> D[Pod 2]
        B --> E[Pod 3]
        C --> F[ConfigMap]
        C --> G[Secrets]
        D --> F
        D --> G
        E --> F
        E --> G
        H[HPA] -.->|scales| B
    end
    I[External Traffic] --> A
    C --> J[(Database)]
    D --> J
    E --> J
    C --> K[(Redis)]
    D --> K
    E --> K
```

### Infrastructure

{{INFRASTRUCTURE_DETAILS}}

**EXAMPLE - Kubernetes Deployment**:
- Helm charts for configuration management
- ConfigMaps for environment variables
- Secrets for sensitive data
- Health probes (liveness/readiness)
- Resource limits and requests
- Horizontal Pod Autoscaling

### Environment Architecture

**Generate a diagram showing environment separation**:

```mermaid
graph TB
    A[Source Code] --> B[Development]
    B --> C[Staging]
    C --> D[Production]
    B --> E[(Dev DB)]
    C --> F[(Staging DB)]
    D --> G[(Prod DB)]
    
    H[Developer] --> B
    I[QA Team] --> C
    J[Ops Team] --> D
```

**Environment Separation**:
{{ENVIRONMENT_DETAILS}}

**EXAMPLE FORMAT**:
- **Development (ENV_NAME)**: Lower resource limits, debug logging, development database
- **Staging (ENV_NAME)**: Production-like configuration, testing environment
- **Production (ENV_NAME)**: High availability, performance tuning, production database

Source: {{DEPLOYMENT_SOURCE}}

---
*Source: {{SOURCE_FILES}}*
