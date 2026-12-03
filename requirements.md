# IncidentHub – Requirements

Derived from `scenario.txt`. When a production system goes down, engineering teams need to coordinate people, understand what's broken, communicate updates, track actions, and document what happened.

## 1. Goal
A small web app where a team can declare an incident, coordinate responders, post status updates, track follow-up actions, and write a postmortem after resolution.

## 2. Constraints
- Time box: 75 minutes.
- Stack: Python 3.11, FastAPI, SQLite, Jinja2 (server-rendered), pytest.
- No authentication, notifications or real-time features (out of scope).
- Session exports pushed progressively to the repo as `sessions/sess1.md`, `sess2.md`, ... Submissions without conversations are marked fail.

## 3. Functional Requirements

### FR1 – Declare and view incidents (understand what's broken)
- Create an incident with: title, description, severity (SEV1–SEV4), affected service.
- List incidents, filterable by status and severity; newest first.
- Incident detail page shows all information below.

### FR2 – Status lifecycle
- Statuses: `investigating` → `identified` → `monitoring` → `resolved`.
- Status can be changed from the detail page; each change is recorded on the timeline.
- Resolving sets `resolved_at`. A resolved incident can be reopened to `investigating`.

### FR3 – Coordinate people
- Add participants to an incident with a name and role (IC, ops, comms, scribe, responder).
- Exactly one incident commander (IC) at a time; assigning a new one replaces the previous.

### FR4 – Communicate updates
- Post timestamped updates (author, message) to an incident.
- Timeline shows updates and status changes in chronological order.

### FR5 – Track actions
- Add actions with description, owner, optional due date.
- Mark an action done or reopen it.
- Detail page shows open vs. done counts.

### FR6 – Document what happened
- Postmortem fields: summary, root cause, impact, lessons learned.
- Can only be created/edited once the incident is `resolved`.
- Shown on the incident detail page.

## 4. Non-Functional Requirements
- Input validation with clear error messages (empty title, invalid severity/status).
- Data persists in a local SQLite file; schema auto-created on startup.
- Each flow covered by pytest tests (happy path plus key validation failures).
- README with setup, run and test instructions.

## 5. Pages / Routes
| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Incident list with filters |
| POST | `/incidents` | Create incident |
| GET | `/incidents/{id}` | Detail page |
| POST | `/incidents/{id}/status` | Change status |
| POST | `/incidents/{id}/updates` | Post update |
| POST | `/incidents/{id}/participants` | Add participant |
| POST | `/incidents/{id}/actions` | Add action |
| POST | `/actions/{id}/toggle` | Toggle action done/open |
| GET/POST | `/incidents/{id}/postmortem` | View/save postmortem |
| GET/POST | `/services` | List/create services (affected service choices) |
| GET | `/metrics` | Metrics page (section 10) |

## 6. Data Model
- `incidents`(id, title, description, severity, status, service_id, created_at, resolved_at)
- `services`(id, name)
- `participants`(id, incident_id, name, role)
- `updates`(id, incident_id, author, message, created_at)
- `timeline_entries`(id, incident_id, kind, actor, detail, created_at) – append-only
- `actions`(id, incident_id, description, owner, due, done)
- `postmortems`(incident_id PK, summary, root_cause, impact, lessons)

## 7. Acceptance Criteria
- A user can go from creating an incident to a saved postmortem entirely through the UI.
- Postmortem is rejected on unresolved incidents.
- Only one commander per incident.
- `pytest` passes.
- Session exports are committed in `sessions/`.

## 8. Out of Scope
Auth, notifications, integrations (Slack/PagerDuty), real-time updates, file attachments.

## 9. Business Rules
- Update cadence: an unresolved incident is overdue when time since its last update exceeds SEV1 15m / SEV2 30m / SEV3 60m / SEV4 none.
- Timeline is append-only; entries are never edited or deleted.

## 10. Metrics
Open incidents by severity, overdue count, open actions, MTTA (creation to first update), MTTR (creation to resolution).

## 11. Delivery Plan
1. Scaffolding and schema (0–10 min)
2. Incidents, services and status transitions (10–25)
3. Participants and single-IC rule (25–35)
4. Updates, timeline and overdue cadence (35–47)
5. Actions (47–55)
6. Postmortem and metrics (55–65)
7. Polish, README, final session export (65–75)
Session exports are committed after each milestone.
