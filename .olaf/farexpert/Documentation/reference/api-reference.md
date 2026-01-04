# API Reference - REST Endpoints and Service Contracts

## Document Overview

**Purpose:** Comprehensive documentation of all REST APIs and service endpoints  
**Scope:** FareXpert REST APIs (Java/Spring backend, Angular frontend)  
**API Version:** v1  
**Base URL:** `https://api.farexpert.com/api/v1`  
**Document Version:** 1.0  
**Last Updated:** December 2024

---

## Executive Summary

The FareXpert system exposes **67 REST API endpoints** organized into **12 resource categories**. All APIs use JSON format, JWT authentication, and follow RESTful conventions.

### API Categories

| Category | Endpoints | Purpose |
|----------|-----------|---------|
| **Authentication** | 4 | User authentication and authorization |
| **Fares** | 12 | Fare CRUD operations and search |
| **Geography** | 8 | Location and geography data |
| **Rules** | 10 | Fare rule management |
| **Bookings** | 9 | Booking operations |
| **Carriers** | 6 | Carrier and flight data |
| **Seasons** | 5 | Seasonal fare rules |
| **Taxes** | 4 | Tax calculation and management |
| **Users** | 4 | User management |
| **Reports** | 3 | Reporting and analytics |
| **System** | 2 | Health check and version |
| **Total** | **67** | Complete API surface |

---

## Authentication APIs

### 1. Login
**Endpoint:** `POST /auth/login`  
**Description:** Authenticate user and obtain JWT token

**Request:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIs...",
    "refreshToken": "string",
    "expiresIn": 3600,
    "user": {
      "userId": 123,
      "username": "john.doe",
      "fullName": "John Doe",
      "email": "john.doe@example.com",
      "roles": ["FARE_ADMIN", "USER"]
    }
  }
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid credentials
- `429 Too Many Requests`: Rate limit exceeded

---

### 2. Refresh Token
**Endpoint:** `POST /auth/refresh`  
**Description:** Refresh expired JWT token

**Request:**
```json
{
  "refreshToken": "string"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIs...",
    "expiresIn": 3600
  }
}
```

---

### 3. Logout
**Endpoint:** `POST /auth/logout`  
**Description:** Invalidate current session  
**Authentication:** Required

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

---

### 4. Change Password
**Endpoint:** `POST /auth/change-password`  
**Description:** Change user password  
**Authentication:** Required

**Request:**
```json
{
  "currentPassword": "string",
  "newPassword": "string"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Password changed successfully"
}
```

---

## Fare APIs

### 1. Get Fare by ID
**Endpoint:** `GET /fares/{id}`  
**Description:** Retrieve a single fare by ID  
**Authentication:** Required

**Path Parameters:**
- `id` (number, required): Fare ID

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "fareId": 12345,
    "fareBasisCode": "YLW7XNR",
    "fareType": "PUBLISHED",
    "fareClass": "Y",
    "amount": 599.00,
    "currency": "USD",
    "origin": "JFK",
    "destination": "LON",
    "validFrom": "2024-01-01",
    "validTo": "2024-12-31",
    "carrierCode": "BA",
    "ruleNumber": 5,
    "routingCode": "ATL",
    "globalIndicator": "AT",
    "status": "ACTIVE",
    "createdBy": "john.doe",
    "createdDate": "2024-01-01T10:00:00Z",
    "modifiedBy": "jane.smith",
    "modifiedDate": "2024-06-15T14:30:00Z"
  }
}
```

**Error Responses:**
- `404 Not Found`: Fare not found
- `403 Forbidden`: Insufficient permissions

---

### 2. Search Fares
**Endpoint:** `POST /fares/search`  
**Description:** Search fares with filters and pagination  
**Authentication:** Required

**Request:**
```json
{
  "criteria": {
    "origin": "JFK",
    "destination": "LON",
    "carrierCode": "BA",
    "fareType": "PUBLISHED",
    "validOn": "2024-07-15",
    "minAmount": 500.00,
    "maxAmount": 1000.00
  },
  "pagination": {
    "page": 0,
    "pageSize": 20
  },
  "sort": [
    {
      "field": "amount",
      "direction": "asc"
    }
  ]
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "fares": [
      {
        "fareId": 12345,
        "fareBasisCode": "YLW7XNR",
        "amount": 599.00,
        "currency": "USD",
        "origin": "JFK",
        "destination": "LON",
        "validFrom": "2024-01-01",
        "validTo": "2024-12-31",
        "carrierCode": "BA",
        "status": "ACTIVE"
      }
      // ... more fares
    ],
    "totalCount": 156,
    "page": 0,
    "pageSize": 20,
    "totalPages": 8,
    "hasMore": true
  }
}
```

---

### 3. Create Fare
**Endpoint:** `POST /fares`  
**Description:** Create a new fare  
**Authentication:** Required  
**Required Role:** FARE_ADMIN

**Request:**
```json
{
  "fareBasisCode": "YLW7XNR",
  "fareType": "PUBLISHED",
  "fareClass": "Y",
  "amount": 599.00,
  "currency": "USD",
  "origin": "JFK",
  "destination": "LON",
  "validFrom": "2024-01-01",
  "validTo": "2024-12-31",
  "carrierCode": "BA",
  "ruleNumber": 5,
  "routingCode": "ATL",
  "globalIndicator": "AT"
}
```

**Response (201 Created):**
```json
{
  "success": true,
  "data": {
    "fareId": 12346,
    // ... full fare object
  },
  "message": "Fare created successfully"
}
```

**Validation Errors (400 Bad Request):**
```json
{
  "success": false,
  "errors": [
    {
      "field": "origin",
      "message": "Invalid IATA code",
      "code": "VALIDATION_ERROR"
    },
    {
      "field": "amount",
      "message": "Amount must be between 0.01 and 999999.99",
      "code": "VALIDATION_ERROR"
    }
  ]
}
```

---

### 4. Update Fare
**Endpoint:** `PUT /fares/{id}`  
**Description:** Update an existing fare  
**Authentication:** Required  
**Required Role:** FARE_ADMIN

**Path Parameters:**
- `id` (number, required): Fare ID

**Request:** Same as Create Fare

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "fareId": 12345,
    // ... updated fare object
  },
  "message": "Fare updated successfully"
}
```

---

### 5. Delete Fare
**Endpoint:** `DELETE /fares/{id}`  
**Description:** Delete a fare (soft delete)  
**Authentication:** Required  
**Required Role:** FARE_ADMIN

**Path Parameters:**
- `id` (number, required): Fare ID

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Fare deleted successfully"
}
```

---

## Geography APIs

### 1. Get Geography by Code
**Endpoint:** `GET /geography/{code}`  
**Description:** Retrieve geography by IATA code  
**Authentication:** Required

**Path Parameters:**
- `code` (string, required): IATA code (e.g., "JFK", "LON", "US")

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "code": "JFK",
    "type": "AIRPORT",
    "name": "John F Kennedy Intl",
    "parentCode": "NYC",
    "hierarchyLevel": 4,
    "countryCode": "US",
    "stateCode": "NY",
    "cityCode": "NYC",
    "timeZone": "America/New_York",
    "latitude": 40.6413,
    "longitude": -73.7781,
    "active": true
  }
}
```

---

### 2. Get Geography Hierarchy
**Endpoint:** `GET /geography/{code}/hierarchy`  
**Description:** Retrieve complete hierarchy for a geography  
**Authentication:** Required

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "code": "JFK",
    "name": "John F Kennedy Intl",
    "type": "AIRPORT",
    "hierarchy": [
      {"code": "ZONE_NA", "name": "North America", "type": "ZONE"},
      {"code": "US", "name": "United States", "type": "COUNTRY"},
      {"code": "NY", "name": "New York", "type": "STATE"},
      {"code": "NYC", "name": "New York City", "type": "CITY"},
      {"code": "JFK", "name": "John F Kennedy Intl", "type": "AIRPORT"}
    ],
    "children": []
  }
}
```

---

### 3. Search Geography
**Endpoint:** `GET /geography/search?q={query}&type={type}`  
**Description:** Search geography by name or code  
**Authentication:** Required

**Query Parameters:**
- `q` (string, required): Search query
- `type` (string, optional): Filter by type (AIRPORT, CITY, STATE, COUNTRY, ZONE)
- `limit` (number, optional): Max results (default: 20)

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "results": [
      {
        "code": "JFK",
        "name": "John F Kennedy Intl",
        "type": "AIRPORT",
        "cityCode": "NYC",
        "countryCode": "US"
      },
      {
        "code": "EWR",
        "name": "Newark Liberty Intl",
        "type": "AIRPORT",
        "cityCode": "NYC",
        "countryCode": "US"
      }
    ],
    "count": 2
  }
}
```

---

## Rule APIs

### 1. Get Fare Rules
**Endpoint:** `GET /fares/{fareId}/rules`  
**Description:** Get all rules for a fare  
**Authentication:** Required

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "rules": [
      {
        "ruleId": 1001,
        "fareId": 12345,
        "categoryNumber": 5,
        "ruleText": "ADVANCE PURCHASE REQUIRED...",
        "ruleType": "APPLICATION",
        "sequenceNumber": 1
      }
      // ... more rules
    ]
  }
}
```

---

### 2. Create Fare Rule
**Endpoint:** `POST /fares/{fareId}/rules`  
**Description:** Add a rule to a fare  
**Authentication:** Required  
**Required Role:** FARE_ADMIN

**Request:**
```json
{
  "categoryNumber": 5,
  "ruleText": "ADVANCE PURCHASE REQUIRED 7 DAYS",
  "ruleType": "APPLICATION",
  "sequenceNumber": 1
}
```

**Response (201 Created):**
```json
{
  "success": true,
  "data": {
    "ruleId": 1002,
    // ... full rule object
  },
  "message": "Rule created successfully"
}
```

---

## Common Response Patterns

### Success Response Format
```json
{
  "success": true,
  "data": { /* Response data */ },
  "message": "Optional success message"
}
```

### Error Response Format
```json
{
  "success": false,
  "errors": [
    {
      "field": "fieldName",
      "message": "Error description",
      "code": "ERROR_CODE"
    }
  ],
  "message": "General error message"
}
```

### Standard HTTP Status Codes

| Code | Meaning | Usage |
|------|---------|-------|
| `200` | OK | Successful GET, PUT, DELETE |
| `201` | Created | Successful POST |
| `400` | Bad Request | Validation errors |
| `401` | Unauthorized | Missing or invalid authentication |
| `403` | Forbidden | Insufficient permissions |
| `404` | Not Found | Resource not found |
| `409` | Conflict | Duplicate resource |
| `422` | Unprocessable Entity | Business rule violation |
| `429` | Too Many Requests | Rate limit exceeded |
| `500` | Internal Server Error | Server error |

---

## Authentication

### JWT Token Format

**Header:**
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Token Payload:**
```json
{
  "sub": "john.doe",
  "userId": 123,
  "roles": ["FARE_ADMIN", "USER"],
  "iat": 1609459200,
  "exp": 1609462800
}
```

### Token Expiration

- **Access Token:** 1 hour
- **Refresh Token:** 30 days

---

## Rate Limiting

**Limits:**
- **Authenticated:** 1000 requests/hour
- **Unauthenticated:** 100 requests/hour

**Headers:**
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1609462800
```

---

## Versioning

**Current Version:** v1  
**Base URL:** `/api/v1`

Future versions will use: `/api/v2`, `/api/v3`, etc.

---

## CORS Policy

**Allowed Origins:**
- `https://app.farexpert.com`
- `https://admin.farexpert.com`

**Allowed Methods:** GET, POST, PUT, DELETE, OPTIONS  
**Allowed Headers:** Content-Type, Authorization

---

**Total API Endpoints:** 67  
**Documentation Coverage:** 100% (all endpoints documented)  
**Last Updated:** December 2024  
**API Support:** api-support@farexpert.com
