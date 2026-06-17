# ADR-002: SDD + DDD + TDD Development Methodology

## Status

Accepted

## Context

All code in this project is written by AI (Claude Code). Without strict
process constraints, AI tends to produce code that "looks right" but may
have subtle bugs, edge-case gaps, or architectural inconsistencies. We need
a methodology that constrains AI at every layer: specification, design, and
implementation.

## Decision

We will follow a three-layered methodology: **SDD + DDD + TDD**.

### SDD (Spec-Driven Development)

Every capability begins with an OpenSpec spec. The spec defines the WHAT
before any HOW is written. Specs are the source of truth.

- Specs live in `docs/specs/` in OpenSpec format.
- A spec includes: user stories, API contracts, data models, error scenarios,
  and acceptance criteria.
- No code is written until the spec is approved.

### DDD (Domain-Driven Design)

Code is organized around the domain model, using the ubiquitous language
defined in CONTEXT.md.

- Each microservice owns a bounded context.
- Domain logic is separated from infrastructure (routes, storage, config).
- Aggregate roots, entities, value objects, and repositories are explicit
  in the code structure.
- The terminology in CONTEXT.md is binding — code must use the same names.

### TDD (Test-Driven Development)

Tests are written before implementation, as executable acceptance criteria
derived from the spec.

- RED: Write a failing test.
- GREEN: Write the minimum code to pass.
- REFACTOR: Improve design while keeping tests green.

## Rationale

1. **SDD ensures alignment**: The spec ensures agreement on WHAT before
   any code is written. Prevents AI from going in the wrong direction.
2. **DDD ensures coherence**: The domain model provides a shared vocabulary
   and clear boundaries. Prevents AI from creating inconsistent abstractions.
3. **TDD ensures correctness**: Tests are executable specifications.
   Prevents AI from writing code that "looks right" but is wrong.
4. **Layered defense**: Each layer catches different classes of errors.
   Spec catches requirement gaps. Domain model catches design inconsistency.
   Tests catch implementation bugs.

## Consequences

### Positive

- Three layers of verification before code is considered done.
- Spec provides traceability from requirement to test to implementation.
- Domain model keeps the codebase coherent as it grows.
- Tests provide a safety net for AI-driven refactoring.

### Negative

- Higher upfront investment per feature.
- Requires discipline to maintain all three layers.
- More artifacts to keep in sync (spec, domain model, tests, code).

## Enforcement

- CI pipeline rejects PRs that lack corresponding specs or tests.
- Coverage below 90% fails the build.
- Tests must run locally with a single `make test` command.
- Specs must be approved before implementation begins.
