# Spec: services/postmortems.py (Postmortem)

**Purpose:** document what happened.

**Interface**
- `save_postmortem(conn, incident_id, summary, root_cause, impact, lessons, actor, now)`: upsert; each field 1-4000 chars. `ConflictError` unless incident status is `resolved`. Appends `postmortem_saved`.
- `get_postmortem(conn, incident_id) -> Row | None`.

**Tests first:** rejected while investigating/identified/monitoring; saved when resolved; second save overwrites and appends another timeline entry; empty field rejected.
