# ADR-003 SQLite file path configuration

- **Status**: accepted · 2026-08-13
- **Affects**: DSN-007, DSN-008, DSN-011, NFR-002
- **Context**: Operators need a known file to back up (NFR-002) and tests need isolation.
- **Decision**: Default path is `data/tasks.db` under the process working directory (create `data/` on startup if missing). Override with environment variable `TASKS_DATABASE_PATH` (filesystem path). Internally build SQLAlchemy URL `sqlite:///{absolute_path}`.
- **Alternatives**:
  - Only a full SQLAlchemy URL env var — flexible but easier to misconfigure for file backup demos
  - Hard-coded path with no override — blocks parallel pytest
- **Consequences**: Handover docs must state the default path and the env override. API error bodies still must not echo absolute paths (NFR-003); logs may.
