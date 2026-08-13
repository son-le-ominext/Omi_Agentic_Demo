# ADR-002 Integer autoincrement task identifiers

- **Status**: accepted · 2026-08-13
- **Affects**: DSN-001, DSN-008, REQ-001
- **Context**: REQ-001 requires unique ids that remain stable across restarts. Clients need a simple id in paths for complete/delete.
- **Decision**: Use SQLite `INTEGER PRIMARY KEY AUTOINCREMENT` exposed as JSON integer `id`.
- **Alternatives**:
  - UUID strings — better for distributed creates; more verbose URLs and storage for a local single-process app
  - Client-supplied ids — complicates uniqueness and trust; not required by REQ
- **Consequences**: Ids are local to one database file; restoring a backup restores the same ids. Merging two DB files is out of scope.
