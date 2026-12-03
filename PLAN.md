# PLAN.md

Milestones match `requirements.md` section 11. Tests first in every milestone. Export the session to `sessions/` and commit after each.

- [ ] **M1 – Scaffolding and schema (0–10 min)**: venv, `requirements.txt`, `app/main.py`, `db.py`, schema, health test
- [ ] **M2 – Incidents, services, status transitions (10–25)**: `rules.py` transitions, create/list/detail, filters
- [ ] **M3 – Participants and single-IC rule (25–35)**: add participant, IC replacement
- [ ] **M4 – Updates, timeline, overdue cadence (35–47)**: updates, append-only timeline, overdue badge
- [ ] **M5 – Actions (47–55)**: add, toggle, counts
- [ ] **M6 – Postmortem and metrics (55–65)**: resolved-only postmortem, `/metrics`
- [ ] **M7 – Polish and wrap-up (65–75)**: README, full `pytest` run, final session export
