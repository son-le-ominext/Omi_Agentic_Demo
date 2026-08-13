# ADR-004 Schema bootstrap via create_all (no Alembic in v1)

- **Status**: accepted · 2026-08-13
- **Affects**: DSN-008, REQ-007, NFR-002
- **Context**: Greenfield single table. Need a documented create and rollback path without introducing migration tooling overhead for the first delivery.
- **Decision**: On lifespan startup, run `Base.metadata.create_all`. Rollback / factory reset = stop process, delete or replace the SQLite file, start process (empty schema recreated).
- **Alternatives**:
  - Alembic from day one — better for evolving schemas; extra ceremony for one table
  - Checked-in empty DB binary — opaque and awkward to diff
- **Consequences**: Any breaking schema change after first customer data requires a new ADR and likely Alembic before altering production-like files. Acceptable for this charter scope.
