# ADR-001 Use SQLAlchemy 2.0 sync Session with SQLite

- **Status**: accepted · 2026-08-13
- **Affects**: DSN-008, DSN-009, DSN-011, NFR-001
- **Context**: Charter mandates FastAPI + SQLite. Need a maintainable persistence layer with clear test overrides, without multi-node concurrency.
- **Decision**: Use SQLAlchemy 2.0 declarative models and a synchronous `Session` per request via FastAPI dependency injection.
- **Alternatives**:
  - Raw `sqlite3` — fewer dependencies, but more hand-written SQL and weaker typing
  - Async SQLAlchemy + aiosqlite — better for high concurrency; unnecessary for single-user local demo and complicates pytest
- **Consequences**: Implementers use sync `def` routes or run sync DB calls in normal FastAPI sync endpoints; keep DB work out of async event-loop routes unless wrapped. Matches NFR-001 local scale.
