# PLAN.md

Milestones match `requirements.md` section 11. Tests first in every milestone. Export the session to `sessions/` and commit after each.

- [x] **M1 – Scaffolding and schema (0–10 min)**: venv, `requirements.txt`, `app/main.py`, `db.py`, schema, health test
- [x] **M2 – Incidents, services, status transitions (10–25)**: `rules.py` transitions, create/list/detail, filters
- [x] **M3 – Participants and single-IC rule (25–35)**: add participant, IC replacement
- [x] **M4 – Updates, timeline, overdue cadence (35–47)**: updates, append-only timeline, overdue badge
- [x] **M5 – Actions (47–55)**: add, toggle, counts
- [x] **M6 – Postmortem and metrics (55–65)**: resolved-only postmortem, `/metrics`
- [x] **M7 – Polish and wrap-up (65–75)**: README, full `pytest` run, final session export
