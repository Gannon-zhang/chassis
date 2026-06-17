# ADR-002: Strict Test-Driven Development

## Status

Accepted

## Context

All code in this project is written by AI (Claude Code). Without strict
process constraints, AI tends to produce code that "looks right" but may
have subtle bugs, edge-case gaps, or architectural inconsistencies.

## Decision

We will follow strict TDD (Red-Green-Refactor) for every line of production
code. No production code may be written without a preceding failing test.

## Rationale

1. **Design quality**: Writing tests first forces thinking about interfaces
   and behavior before implementation.
2. **Safety net**: A comprehensive test suite protects against regression
   when AI refactors or extends code.
3. **AI constraint**: Tests serve as an executable specification that
   constrains AI behavior more effectively than documentation alone.
4. **Verification**: The test suite provides objective evidence that the
   code works, rather than relying on subjective "looks correct" assessment.

## Consequences

### Positive

- Higher confidence in AI-generated code.
- Documentation of expected behavior through test cases.
- Easier refactoring (tests catch regressions).
- Catches edge cases early in the design phase.

### Negative

- Slower initial development velocity.
- Requires discipline to maintain the RED-GREEN-REFACTOR cycle.
- Requires thoughtful test design (tests that test the wrong thing are worse
  than no tests).

## Enforcement

- CI pipeline rejects PRs that reduce coverage below 90%.
- The CLAUDE.md mandates TDD as a hard rule.
- Tests must run locally with a single `make test` command.
