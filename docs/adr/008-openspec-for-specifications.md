# ADR-008: OpenSpec for Specifications

## Status

Accepted

## Context

SDD (Spec-Driven Development) requires a specification format and tooling.
The tooling must provide validation, lifecycle management, and integration
with AI coding agents (Claude Code).

## Decision

We will use the **OpenSpec CLI** (`@fission-ai/openspec`) for all
specifications. This is an npm package that provides:

- `openspec init` — initialize the spec system in a project
- `openspec validate` — validate specs against structural rules
- `openspec list` — list active changes
- `openspec show` — display a specific change
- `openspec archive` — archive completed specs and merge into main specs
- `/opsx:propose` — Claude Code slash command to create a new proposal
- `/opsx:apply` — Claude Code slash command to apply a change
- `/opsx:archive` — Claude Code slash command to archive a completed change

## Rationale

1. **Structured validation**: `openspec validate` checks that specs conform
   to required structure (proposal, specs, design, tasks). Catches formatting
   errors before code is written.
2. **AI-native workflow**: The `/opsx:` slash commands are designed for
   Claude Code integration. Propose → Apply → Archive mirrors our workflow.
3. **Change tracking**: Each change is a separate directory with proposal,
   spec deltas, design, and tasks. Clear traceability.
4. **CI integration**: `openspec validate --strict --json` produces
   machine-readable output for CI pipelines.

## Directory Structure

OpenSpec manages two top-level directories:

```
openspec/
├── specs/          # Current system behavior (the "what is")
│   ├── auth/
│   ├── database/
│   └── gateway/
└── changes/        # Active proposals (the "what will change")
    └── add-document-query/
        ├── proposal.md
        ├── specs.md
        ├── design.md
        └── tasks.md
```

When a change is archived, its spec deltas merge into `specs/`.

## Validation Rules

`openspec validate` checks:

- **ERROR**: Missing required headers (`## Purpose`, `## Requirements`)
- **ERROR**: Empty delta sections
- **ERROR**: ADDED requirements lacking `SHALL` or `MUST` keywords
- **ERROR**: Missing scenarios for requirements
- **WARNING**: Purpose too brief (< 50 chars)
- **WARNING**: Requirement has no scenarios
- **INFO**: Requirement text too long (> 500 chars)

Exit code 0 = all valid, 1 = failure.

## Workflow

```
openspec init                    # One-time setup
/opsx:propose "Add X feature"    # Create proposal, specs, design, tasks
openspec validate <change-name>  # Validate before applying
/opsx:apply                      # Implement the change (TDD)
openspec archive <change-name>   # Merge specs, clean up
```
