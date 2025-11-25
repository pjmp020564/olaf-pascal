# Technical Architecture Overview

## System Design

Entity Manager follows a three-tier architecture pattern with clear separation between presentation, business logic, and data access layers.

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
    
    style A fill:#1a1a1a,stroke:#fff,color:#fff
    style B fill:#2d2d2d,stroke:#fff,color:#fff
    style C fill:#2d2d2d,stroke:#fff,color:#fff
    style D fill:#2d2d2d,stroke:#fff,color:#fff
    style E fill:#2d2d2d,stroke:#fff,color:#fff
    style F fill:#2d2d2d,stroke:#fff,color:#fff
    style G fill:#2d2d2d,stroke:#fff,color:#fff
    style H fill:#2d2d2d,stroke:#fff,color:#fff
    style I fill:#2d2d2d,stroke:#fff,color:#fff
    style J fill:#1a1a1a,stroke:#fff,color:#fff
    style K fill:#1a1a1a,stroke:#fff,color:#fff
    style L fill:#1a1a1a,stroke:#fff,color:#fff
    style M fill:#1a1a1a,stroke:#fff,color:#fff
```

## Architectural Patterns

### 1. Layered Architecture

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

### 2. Dependency Injection

Services are dynamically loaded and injected into controllers:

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

### 3. Repository Pattern

Data access is abstracted through Sequelize models:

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

### 4. Middleware Pipeline

Express middleware executes in a defined order:

1. **Morgan** - HTTP request logging
2. **Compression** - Response compression
3. **Body Parser** - Request body parsing
4. **Helmet** - Security headers
5. **CORS** - Cross-origin resource sharing
6. **Cookie Parser** - Cookie handling
7. **Authentication** - JWT validation
8. **Route Handlers** - Business logic
9. **Error Middleware** - Centralized error handling

## Technology Stack Details

### Backend Technologies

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

### Frontend Technologies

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

### Core Entities

**ssp_entities** (Main Table)
- Stores both components and packages
- Polymorphic type field distinguishes entity types
- Soft delete support
- Audit timestamps

**Key Fields:**
- `id` - Primary key
- `name` - Entity name (unique)
- `abbreviation` - Short identifier
- `type` - 'component' or 'package'
- `owner` - Responsible team/person
- `status` - Workflow status
- `parent_component` - Foreign key for packages
- `created_at` - Creation timestamp
- `last_update` - Modification timestamp

**Associations:**
- Components have many Packages (one-to-many)
- Packages have many Input APIs (many-to-many)
- Packages have many Package Clients (many-to-many)
- Entities have many History records (one-to-many)
- Entities belong to Groups (many-to-many)

### Supporting Tables

**repositories**
- Code repository metadata
- Links to Bitbucket

**history**
- Audit trail for all modifications
- Stores before/after snapshots
- User attribution

**groups**
- Logical grouping of entities
- Access control boundaries

**mach_types**
- Machine type configurations
- Deployment target specifications

## Security Architecture

### Authentication Flow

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

### Authorization Levels

**Read-only Access**
- View components and packages
- Query historical data
- Export data

**Read-write Access**
- Create/update/delete components
- Modify package dependencies
- Change status workflows
- Manage groups

### Security Measures

1. **JWT Token Validation**
   - Signature verification
   - Expiration checking
   - Payload validation

2. **Input Sanitization**
   - SQL injection prevention (via ORM)
   - XSS protection
   - Parameter validation

3. **CORS Configuration**
   - Allowed origins whitelist
   - Credential handling
   - Header restrictions

4. **Helmet Security Headers**
   - Content Security Policy
   - X-Frame-Options
   - X-Content-Type-Options

## Caching Strategy

### Cache Layers

**Application Cache (Redis)**
- Component metadata
- Package dependency trees
- Machine type configurations
- User sessions

**Cache Invalidation**
- Time-based expiration (TTL)
- Event-based invalidation on updates
- Cascade invalidation for related entities

### Cache Keys

```javascript
// Component cache key pattern
const componentKey = `c_${componentName}`;

// Package cache key pattern
const packageKey = `p_${packageName}`;

// Dependency tree cache
const depTreeKey = `dep_tree_${componentId}`;
```

## Error Handling

### Error Hierarchy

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

### Error Response Format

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

## Performance Optimization

### Database Optimization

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

### API Optimization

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

## Scalability Considerations

### Horizontal Scaling

- Stateless API design enables multiple instances
- Load balancer distribution
- Session storage in Redis (not in-memory)

### Database Scaling

- Read replicas for query distribution
- Connection pool sizing per instance
- Query result caching

### Monitoring and Observability

- Winston logging to centralized log aggregation
- Performance metrics collection
- Health check endpoints
- Error rate monitoring

## Deployment Architecture

### Container Strategy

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

### Kubernetes Deployment

- Helm charts for configuration management
- ConfigMaps for environment variables
- Secrets for sensitive data
- Health probes (liveness/readiness)
- Resource limits and requests
- Horizontal Pod Autoscaling

### Environment Separation

- **Development (NET6)**: Lower resource limits, debug logging
- **Staging (NET6)**: Production-like configuration, testing
- **Production (ERD6)**: High availability, performance tuning
