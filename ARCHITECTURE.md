# ARCHITECTURE.md – IncidentHub

## Modules
| Module | Responsibility |
|---|---|
| `app/main.py` | Create FastAPI app, init DB, include routers |
| `app/db.py` | SQLite connection, schema creation |
| `app/rules.py` | Pure rules: allowed status transitions, overdue calculation, validation enums |
| `app/metrics.py` | Aggregate queries for the metrics page |
| `app/services/*` | Per-entity functions (create, list, get) that enforce rules and append timeline entries |
| `app/routers/*` | HTTP handlers, form parsing, rendering |
| `app/templates/*` | Jinja2 pages |

## Data model
- **Service**: id, name (unique)
- **Incident**: id, title, description, severity (SEV1–SEV4), status, service_id, created_at, resolved_at (nullable), last_update_at
- **Participant**: id, incident_id, name, role (IC, ops, comms, scribe, responder), joined_at
- **Update**: id, incident_id, author, message, created_at (human status communication)
- **Action**: id, incident_id, description, owner, due (nullable), status (open/done), created_at, completed_at
- **TimelineEntry**: id, incident_id, kind (created, status_change, participant_added, ic_changed, update, action_added, action_done, postmortem_saved), actor, detail, created_at. **Append-only.**
- **Postmortem**: incident_id (PK), summary, root_cause, impact, lessons

## Routes / pages
| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Incident list, filter by status/severity, overdue badge |
| GET/POST | `/services` | List/create services |
| POST | `/incidents` | Create incident |
| GET | `/incidents/{id}` | Detail: timeline, participants, actions, postmortem |
| POST | `/incidents/{id}/status` | Change status |
| POST | `/incidents/{id}/participants` | Add participant |
| POST | `/incidents/{id}/updates` | Post update |
| POST | `/incidents/{id}/actions` | Add action |
| POST | `/actions/{id}/toggle` | Mark done/open |
| GET/POST | `/incidents/{id}/postmortem` | View/save postmortem |
| GET | `/metrics` | Metrics page |

## Business rules
1. **Status transitions**: `investigating → identified → monitoring → resolved`. Also allowed: `identified → resolved`, `monitoring → investigating` (regression), `resolved → investigating` (reopen, clears `resolved_at`). Anything else is rejected.
2. **Single IC**: at most one Participant with role IC per incident. Assigning a new IC replaces the old one (old becomes `responder`) and appends an `ic_changed` entry.
3. **Overdue cadence**: an unresolved incident is overdue when `now - last_update_at` exceeds SEV1 15 min, SEV2 30 min, SEV3 60 min; SEV4 is never overdue. `last_update_at` starts at `created_at` and is bumped by each Update. Resolved incidents are never overdue.
4. **Timeline**: every mutation appends a TimelineEntry in the same transaction; no edits or deletes.
5. **Postmortem** only when status is `resolved`.
6. **Metrics**: open incidents by severity, overdue count, open actions, MTTA (creation → first Update), MTTR (creation → resolved_at, resolved incidents only).
