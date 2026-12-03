# IncidentHub

When a production system goes down, a team has to coordinate people, understand what's broken, communicate updates, track actions and document what happened. IncidentHub is a small web app for that.

**Stack:** Python 3.11+, FastAPI, SQLite (stdlib `sqlite3`), Jinja2 server-rendered pages, pytest. No auth, notifications or real-time features (out of scope).

## Quick start
```bash
python3 -m venv .venv && source .venv/bin/activate   # Python 3.11+
pip install -r requirements.txt
uvicorn app.main:app --reload                        # http://127.0.0.1:8000
pytest -q                                            # run the tests
```
- The SQLite file defaults to `incidenthub.db`; override with `INCIDENTHUB_DB=/path/to.db`. The schema is created on startup.
- Tests use a temporary database per test and never touch the dev database.

## The flow: from outage to postmortem
1. **Register services** at `/services` (e.g. "checkout-api"). Incidents are filed against a service.
2. **Declare an incident** on `/`: title, description, severity (SEV1-SEV4) and service. It starts as `investigating`.
3. **Coordinate people** on the incident page: add participants with a role (IC, ops, comms, scribe, responder). There is only one Incident Commander; adding a new IC demotes the previous one to responder.
4. **Communicate**: post updates. Each update resets the overdue clock.
5. **Track actions**: add actions with an owner and optional due date, and toggle them open/done. Actions can still be added after resolution.
6. **Move the status**: `investigating -> identified -> monitoring -> resolved`. A resolved incident can be reopened to `investigating`.
7. **Write the postmortem** once the incident is `resolved`: summary, root cause, impact, lessons.
8. **Review `/metrics`**: open incidents by severity, overdue count, open actions, MTTA and MTTR.

Every change above is recorded on the incident's **timeline**, which is append-only (enforced by database triggers).

## Key rules
| Rule | Detail |
|---|---|
| Status transitions | investigating->identified; identified->monitoring or resolved; monitoring->resolved or investigating; resolved->investigating. Anything else is rejected (409). |
| Single IC | At most one participant with role IC per incident. |
| Overdue cadence | An unresolved incident is overdue when the time since its last update exceeds SEV1 15 min / SEV2 30 min / SEV3 60 min. SEV4 is never overdue. |
| Resolved lock | Updates and participant changes are rejected until reopened. Actions and the postmortem are still allowed. |
| Postmortem | Only allowed on a resolved incident. |

## Routes
| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Incident list, filter by `status` / `severity` |
| POST | `/incidents` | Create incident |
| GET | `/incidents/{id}` | Detail: timeline, participants, updates, actions, postmortem |
| POST | `/incidents/{id}/status` | Change status |
| POST | `/incidents/{id}/participants` | Add participant |
| POST | `/incidents/{id}/updates` | Post update |
| POST | `/incidents/{id}/actions` | Add action |
| POST | `/actions/{id}/toggle` | Toggle action done/open |
| GET/POST | `/incidents/{id}/postmortem` | View / save postmortem |
| GET/POST | `/services` | List / create services |
| GET | `/metrics` | Metrics page |
| GET | `/health` | Health check |

Invalid input returns 400, unknown ids 404, rule violations 409.

## Screenshots
All images are in [`screenshots/`](screenshots/).

**Declare an incident** (step 2) with the status/severity filters above it
![Declare incident](screenshots/01-declare-incident.png)

**Incident list** with severity badge, status and service
![Incident list](screenshots/02-incident-list.png)

**Incident detail**: status change, participants (single IC, role picker) and updates (steps 3-4, 6)
![Incident detail - participants](screenshots/03-incident-detail-participants.png)

**Incident detail**: actions, postmortem (locked until resolved) and the append-only timeline (steps 5, 7)
![Incident detail - actions and timeline](screenshots/04-incident-detail-actions-timeline.png)

**Metrics** page (step 8)
![Metrics](screenshots/05-metrics.png)

## Project layout
```
app/
  main.py  db.py  errors.py  rules.py  metrics.py
  services/    # domain logic per entity; appends timeline entries
  routers/     # thin HTTP handlers
  templates/   # Jinja2 pages
  *.spec.md    # a spec beside each module
tests/         # unit, service and route tests
screenshots/   # app screenshots used in this README
sessions/      # exported Claude Code conversations (sess1.md, sess2.md, ...)
```

## How this was built
Spec-first: `requirements.md` (what), `ARCHITECTURE.md` (how), a `*.spec.md` per module, then tests before code, one milestone at a time (`PLAN.md`). Working rules are in `CLAUDE.md`; the test plan is in `Test.md`. Conversation exports are committed progressively under `sessions/`.
