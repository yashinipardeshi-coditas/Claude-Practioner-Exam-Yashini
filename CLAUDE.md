# CLAUDE.md – IncidentHub

Incident coordination app. See `requirements.md` (what), `ARCHITECTURE.md` (how), `PLAN.md` (order of work).

## Stack
Python 3.11, FastAPI, SQLite (stdlib `sqlite3`), Jinja2 server-rendered templates, pytest.

## Commands
```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload      # run at http://127.0.0.1:8000
pytest -q                          # run tests
```

## Folder layout
```
app/
  main.py        # app + router wiring
  db.py          # connection, schema init
  rules.py       # pure business rules (transitions, cadence)
  metrics.py     # metrics queries
  services/      # data-access / domain functions per entity
  routers/       # thin HTTP handlers
  templates/     # Jinja2 pages
tests/           # mirrors app/
sessions/        # sess1.md, sess2.md ... exported conversations
```

## Coding rules
- Small functions, one job each; routers stay thin and call service functions.
- Validate all input (required fields, enum values, lengths) and return clear errors.
- Timeline is append-only: never UPDATE or DELETE `timeline_entries`; every state change appends one.
- Tests before implementation: write the failing test, then the code.
- Business rules live in `rules.py` as pure functions so they are trivially testable.
- Use parameterized SQL only. No new dependencies without a reason.

## Definition of done
- Behavior matches `requirements.md` and `ARCHITECTURE.md`.
- Tests written first, covering happy path and key validation failures; `pytest` passes.
- Input validated; state changes appear on the timeline.
- The PLAN.md milestone is ticked.
- Session export saved to `sessions/` and committed (progressively, one per milestone).
