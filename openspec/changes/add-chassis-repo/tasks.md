## 1. Query model (query-model spec)

- [ ] 1.1 Write tests for QueryFilter — eq, neq, gt, gte, lt, lte, in, like operators (RED)
- [ ] 1.2 Write tests for Sort — single field, multi-field, asc/desc (RED)
- [ ] 1.3 Write tests for Pagination — defaults, bounds, 1-indexed, capped at 100 (RED)
- [ ] 1.4 Write tests for PaginatedResult — typed items, computed pages, empty list (RED)
- [ ] 1.5 Implement QueryFilter, Sort, Pagination, PaginatedResult in `filters.py` (GREEN)
- [ ] 1.6 Refactor: verify types, immutability, edge cases

## 2. Session dependency (session-di spec)

- [ ] 2.1 Write tests for `get_session` — yields session, closes after request, auto-commit on success (RED)
- [ ] 2.2 Write tests for `setup_repo` — configures engine from ChassisConfig, SQLite with StaticPool (RED)
- [ ] 2.3 Write tests for `SessionDep` — FastAPI compatibility, typed annotation (RED)
- [ ] 2.4 Write tests for rollback on exception — failed request does not persist data (RED)
- [ ] 2.5 Implement `get_session`, `setup_repo`, `SessionDep` in `session.py` (GREEN)
- [ ] 2.6 Refactor: verify session lifecycle, engine disposal, type annotations

## 3. Base repository (base-repository spec)

- [ ] 3.1 Write tests for `get_by_id` — existing entity, non-existent entity (RED)
- [ ] 3.2 Write tests for `list` — default pagination, custom pagination, filters, sort, empty (RED)
- [ ] 3.3 Write tests for `create` — valid data, auto-generated id (RED)
- [ ] 3.4 Write tests for `update` — existing entity, non-existent raises NotFoundError (RED)
- [ ] 3.5 Write tests for `delete` — existing returns True, non-existent returns False (RED)
- [ ] 3.6 Write tests for multi-tenant or complex scenario (edge cases) (RED)
- [ ] 3.7 Implement `BaseRepository[T]` in `base.py` (GREEN)
- [ ] 3.8 Refactor: verify generic typing, session usage, error handling

## 4. Integration verification

- [ ] 4.1 Run full test suite — all tests pass, coverage >= 90%
- [ ] 4.2 Run ruff check and ruff format — all pass
- [ ] 4.3 Run pyright strict mode — no errors
- [ ] 4.4 Verify import: `from chassis_repo import BaseRepository, SessionDep, QueryFilter, Pagination`
