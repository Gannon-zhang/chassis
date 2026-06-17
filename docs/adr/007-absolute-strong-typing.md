# ADR-007: Absolute Strong Typing

## Status

Accepted

## Context

Python's dynamic type system allows variables, parameters, and return values
to be untyped. In an AI-generated codebase, missing type annotations lead to:
- AI making incorrect assumptions about data shapes.
- Bugs that manifest only at runtime.
- Difficulty refactoring (no static analysis to catch breakage).
- Harder code review (reviewers must infer types mentally).

## Decision

We will enforce **absolute strong typing** across the entire codebase:

1. **Every variable, parameter, return type, and attribute MUST have an
   explicit type annotation.** No inferred types.
2. `pyright` runs in **strict** mode. All strict diagnostics are errors.
3. `Any` is forbidden unless the value is genuinely, provably dynamic at
   runtime (e.g., user-submitted JSON of unknown shape). Even then, use a
   recursive type alias like `JsonValue` rather than `Any`.
4. Generic types (`dict`, `list`, `set`, `tuple`) must always include type
   arguments. No bare `dict` — write `dict[str, int]`.
5. `Optional[x]` is forbidden — use `x | None`.
6. `# type: ignore` requires a comment explaining why and explicit approval.

## Rationale

1. **Compile-time safety**: pyright strict mode catches type errors before
   runtime. Prevents entire classes of bugs.
2. **AI constraint**: Explicit types constrain AI to correct data shapes.
   Unannotated code lets AI drift into incorrect assumptions.
3. **Self-documenting code**: Types serve as documentation. A function
   signature tells you exactly what it expects and returns.
4. **Refactoring confidence**: Rename a field, and pyright finds every
   caller that breaks.

## Consequences

### Positive

- Type errors caught at development time, not runtime.
- Code is self-documenting (types = documentation).
- AI produces more correct code on the first attempt.
- Safe refactoring with static analysis.

### Negative

- More verbose code (every variable annotated).
- Learning curve for advanced typing constructs (TypeVar, Protocol, etc.).
- Some Python patterns are harder to type (highly dynamic code, decorators).

## Enforcement

- `pyright` strict mode in CI. Any strict diagnostic fails the build.
- Code review must verify that every line has explicit types.
- `make typecheck` must pass before commit.
- The `reportUnknown*` rules in pyproject.toml are all set to `true` —
  no unknown types anywhere.
