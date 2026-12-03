# Spec: services/updates.py (Update)

**Purpose:** human status updates and the overdue clock.

**Interface**
- `post_update(conn, incident_id, author, message, now) -> int`: author 1-80, message 1-1000. `ConflictError` if incident resolved.
- `list_updates(conn, incident_id) -> list[Row]` ascending.

**Rules:** sets `incidents.last_update_at = now`; appends `update` timeline entry; all in one transaction.

**Tests first:** happy path bumps `last_update_at`; overdue flips back to false after an update; blank fields rejected; resolved rejected.
