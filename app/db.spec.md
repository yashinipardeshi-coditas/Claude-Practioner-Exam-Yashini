# Spec: db.py

**Purpose:** SQLite connection handling and schema.

**Interface**
- `get_conn(db_path=None)` -> `sqlite3.Connection` with `row_factory=sqlite3.Row` and `PRAGMA foreign_keys=ON`.
- `init_db(conn)` creates tables if missing (idempotent).
- `transaction(conn)` context manager: commit on success, rollback on exception.
- Default path from env `INCIDENTHUB_DB`, else `incidenthub.db`.

**Schema** (see ARCHITECTURE.md): `services`, `incidents`, `participants`, `updates`, `actions`, `timeline_entries`, `postmortems`.
- CHECK constraints for severity, status, role, action status.
- Unique index: one IC per incident (`participants(incident_id) WHERE role='IC'`).
- Triggers on `timeline_entries` that RAISE on UPDATE and DELETE (append-only enforced at DB level).
- Timestamps stored as ISO-8601 UTC strings.

**Tests first:** init twice is safe; invalid severity rejected; second IC row rejected; UPDATE/DELETE on timeline raises.
