# ADR-004: Database Service as First Capability

## Status

Accepted

## Context

We need to start building capabilities. The first capability should be the
simplest, most foundational one that other capabilities can build upon.

## Decision

The Database Service will be the first capability implemented.

## Rationale

1. **Foundation**: Most BaaS features depend on data storage. Implementing
   the database service first creates a foundation for everything else.
2. **Simplicity**: CRUD on JSON documents is well-understood and easy to
   implement and test.
3. **Demonstrates architecture**: The database service exercises the full
   architecture pattern (service, tests, shared library, API gateway routing).
4. **Immediate value**: A working database service is immediately useful
   for prototyping frontend applications.

## Database Service Scope (v1)

- Collection management (CRUD)
- Document management (CRUD)
- Basic querying (equality, comparison, pagination, sorting)
- Multi-tenant isolation
- Schema-optional design (documents are JSON, schema is optional)

## Non-Goals for v1

- Complex aggregations
- Cross-collection queries
- Full-text search
- Real-time subscriptions
- File attachments
