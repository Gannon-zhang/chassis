# my-baas Domain Language

## Core Concepts

### Tenant

An organization or individual customer using the my-baas platform.

- Has a unique tenant ID
- Has a name, contact information, subscription plan
- Owns all resources created by their applications
- Tenant isolation: a tenant can NEVER see another tenant's data
- Identified via API key in request headers

### Application

A project or app created by a tenant within my-baas.

- Belongs to exactly one tenant
- Has its own set of Collections, Documents, and configurations
- Has a unique application ID (unique within the tenant)
- Can have multiple API keys for different access levels

### Collection

A container for documents, analogous to a table in relational databases
or a collection in MongoDB.

- Belongs to exactly one application (and transitively one tenant)
- Has a name, description, and optional schema
- Can have indexes for query performance
- Documents in a collection may have different schemas (schemaless) or
  conform to a defined schema (schema-on-write or schema-on-read)

### Document

A JSON-like record stored in a collection.

- Belongs to exactly one collection
- Has a unique document ID (UUID)
- Contains arbitrary key-value data (must be JSON-serializable)
- Has system fields: `id`, `created_at`, `updated_at`, `tenant_id`
- User-defined fields are stored alongside system fields

### Schema

An optional definition of the expected structure of documents in a collection.

- Defines field names, types, and validation rules
- Can be strict (reject non-conforming documents) or permissive (warn only)
- Supports: string, number, boolean, object, array, null
- Does NOT include document-level relationships (no foreign keys)

### Index

A data structure that improves query performance on a collection.

- Defined on one or more document fields
- Can be unique (enforces uniqueness of the indexed field combination)
- Types: single-field, compound, unique

### Query

A request to filter documents in a collection.

- Supports: equality, comparison (`$gt`, `$lt`, `$gte`, `$lte`),
  logical (`$and`, `$or`), existence (`$exists`), pattern matching (`$regex`)
- Supports: pagination (offset/limit), sorting, field projection
- Results are always scoped to the tenant/application

## Service Definitions

### Gateway Service

The public-facing entry point for all client requests.

- **Responsibility**: Authentication, routing, rate limiting, request logging
- **Exposes**: Entire public API surface
- **Depends on**: All internal services
- **Does NOT**: Contain business logic, store data

### Database Service

The core data storage capability.

- **Responsibility**: Collection management, document CRUD, querying, indexing
- **Exposes**: RESTful API for collections and documents
- **Depends on**: Nothing (has its own storage backend)
- **Does NOT**: Handle authentication, manage users

### Future Services (Not Yet Implemented)

- **Auth Service**: User management, API keys, OAuth, sessions
- **Storage Service**: File upload/download, CDN integration
- **Functions Service**: Serverless function execution
- **Webhook Service**: Event-driven HTTP callbacks
- **Queue Service**: Async task management
- **Analytics Service**: Usage tracking, metrics

## API Terminology

### RESTful Conventions

- Base URL: `https://api.my-baas.dev/v1`
- Collection resources: plural nouns (`/collections`, `/documents`)
- Document resources: plural noun with ID (`/collections/{id}`, `/documents/{id}`)
- Nested resources: `/applications/{app_id}/collections/{coll_id}/documents`
- Create: `POST /resource`
- Read (list): `GET /resource`
- Read (single): `GET /resource/{id}`
- Update (full): `PUT /resource/{id}`
- Update (partial): `PATCH /resource/{id}`
- Delete: `DELETE /resource/{id}`
- Query: `POST /resource/query`

### Common Request/Response Patterns

All responses wrap data in a standard envelope:

```json
{
  "data": { "..." },
  "meta": { "page": 1, "per_page": 20, "total": 100 }
}
```

Error responses:

```json
{
  "error": {
    "code": "COLLECTION_NOT_FOUND",
    "message": "Collection with ID 'abc' not found",
    "details": { "collection_id": "abc" }
  }
}
```

- Pagination: `?page=1&per_page=20` (1-indexed, capped at 100)
- Sorting: `?sort=field_name:asc` or `?sort=field_name:desc`
- Field selection: `?fields=id,name,created_at`

### Authentication

- API key passed in header: `X-API-Key: <key>`
- Gateway validates key and injects tenant_id and app_id into downstream requests
- Internal services trust the `X-Tenant-ID` and `X-App-ID` headers from the gateway

## Relationship Map

```
Tenant (1) ----< (N) Application
Application (1) ----< (N) Collection
Collection (1) ----< (N) Document
Collection (1) ----< (N) Index
Index (1) ----< (N) IndexedField

Query is a transient operation on a Collection
Schema is an optional constraint on a Collection
```

## Important Terminology Notes

- "Create a document" not "insert a document"
- "Collection" not "table" (though they are analogous)
- "Tenant" not "customer" or "organization" in code
- "Capability" refers to a complete BaaS feature (not a service)
- "Service" refers to the microservice that implements a capability
- Never use "model" ambiguously — clarify "Pydantic model" vs "data model" vs "ML model"
