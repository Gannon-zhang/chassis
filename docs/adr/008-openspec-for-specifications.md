# ADR-008: OpenSpec for Specifications

## Status

Accepted

## Context

SDD (Spec-Driven Development) requires a specification format. The format
must be structured enough to be useful as a development artifact, but
readable enough for human review. It must capture user stories, API contracts,
data models, error scenarios, and acceptance criteria.

## Decision

We will use **OpenSpec** format for all specifications. Specs live in
`docs/specs/` and are the single source of truth for each capability.

## Rationale

1. **Structured yet readable**: OpenSpec provides a clear template without
   being overly rigid. Markdown-based, easy to review in PRs.
2. **Traceability**: Each spec section (user story, API contract, acceptance
   criteria) maps directly to tests and implementation.
3. **Versioning**: Specs are versioned (v1, v2, etc.) alongside the code,
   providing a history of API evolution.
4. **Single source of truth**: When spec, code, and tests disagree, the
   spec wins. This prevents AI from drifting from requirements.

## Spec Format

Each spec contains:

- **Metadata**: capability, version, status, author, date
- **User Stories**: who needs what and why
- **API Contract**: endpoints, request/response schemas, error codes
- **Data Model**: entities, fields, types, constraints
- **Error Scenarios**: what can go wrong and how it's reported
- **Acceptance Criteria**: verifiable conditions that prove the spec is met

## Spec Lifecycle

```
Draft → Approved → Implemented → Archived
```

- **Draft**: Spec is being written and reviewed.
- **Approved**: Spec is reviewed and ready for implementation.
- **Implemented**: All acceptance criteria have passing tests.
- **Archived**: Spec is superseded by a newer version.

## Directory Structure

```
docs/specs/
├── index.md              # Spec index with status table
├── template.md           # Reusable spec template
├── database-service/
│   ├── v1-collections.md
│   ├── v1-documents.md
│   └── v1-query.md
└── gateway/
    └── v1-routing.md
```
