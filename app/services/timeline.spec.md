# Spec: services/timeline.py (TimelineEntry)

**Purpose:** the only writer/reader of `timeline_entries`. Append-only.

**Interface**
- `append(conn, incident_id, kind, actor, detail, now) -> int`.
- `list_entries(conn, incident_id) -> list[Row]` ascending by `created_at`, then id.
- No update or delete function exists, by design.

**Kinds:** created, status_change, participant_added, ic_changed, update, action_added, action_done, action_reopened, postmortem_saved.

**Rules:** `kind` must be in the list; `actor` defaults to `"system"` if blank. Called inside the caller's transaction so state change and entry commit together.

**Tests first:** ordering; unknown kind rejected; direct SQL UPDATE/DELETE fails (db trigger).
