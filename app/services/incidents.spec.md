# Spec: services/incidents.py (Incident)

**Purpose:** incident lifecycle.

**Interface**
- `create_incident(conn, title, description, severity, service_id, actor, now) -> int`: title 1-120, description <=2000, severity valid, service must exist. Status starts `investigating`; `last_update_at = created_at`. Appends `created`.
- `list_incidents(conn, status=None, severity=None, now) -> list[dict]` newest first; each row includes `overdue` bool and service name.
- `get_incident(conn, incident_id) -> Row` or `NotFoundError`.
- `change_status(conn, incident_id, new_status, actor, now)`: validates via `rules.validate_transition`; `resolved` sets `resolved_at`; leaving resolved clears it; appends `status_change` with `from -> to`.

**Rules:** filters validated against enums; unknown filter value -> `ValidationError`.

**Tests first:** create happy path + each validation; filter combos; every legal and illegal transition; resolved_at set and cleared; timeline entry per change.
