# Spec: routers/incidents.py

**Purpose:** incident pages and status change.

**Routes**
- `GET /` list; query params `status`, `severity`; renders `incidents_list.html` with overdue badge and create form (service dropdown).
- `POST /incidents` form: title, description, severity, service_id, actor -> 303 to `/incidents/{id}`.
- `GET /incidents/{id}` renders detail: incident, timeline, participants, updates, actions with counts, postmortem, overdue state.
- `POST /incidents/{id}/status` form: status, actor -> 303 back to detail.

**Rules:** thin; parse form, call `services.incidents`, redirect. Errors via main handlers.

**Tests first (TestClient):** create then detail 200; invalid severity 400; filter query; legal and illegal status change (303 / 409); missing id 404.
