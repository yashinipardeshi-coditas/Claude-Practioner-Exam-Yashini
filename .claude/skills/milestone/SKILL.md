---
name: milestone
description: Run the IncidentHub per-milestone loop (tests first, implement, tick PLAN.md, session export, commit). Use when starting or finishing a PLAN.md milestone (M1-M7).
---

# Milestone loop

Follow these steps in order for the current milestone in `PLAN.md`. Rules come from `CLAUDE.md`; do not restate or override them.

1. **Scope**: Read the milestone in `PLAN.md` and the matching parts of `requirements.md` and `ARCHITECTURE.md`. State the milestone and what it covers in one or two lines.
2. **Tests first**: Write failing tests in `tests/` (mirroring `app/`) covering the happy path and key validation failures. Run `pytest -q` and confirm they fail for the right reason.
3. **Implement**: Write the smallest code to pass. Business rules go in `app/rules.py`, routers stay thin, SQL is parameterized, and `timeline_entries` is append-only.
4. **Verify**: Run `pytest -q`. All tests must pass. If anything fails, report the output and fix it before continuing.
5. **Tick**: Change the milestone's `- [ ]` to `- [x]` in `PLAN.md`.
6. **Export reminder**: Tell the user to export this conversation to `sessions/sessN.md`, where N is the milestone number. Do not skip this: submissions without conversations fail. Check that the file exists before committing.
7. **Commit**: Once the export exists, commit the code, tests, `PLAN.md` and the session file together with a message like `M2: incidents, services, status transitions`. Commit only when the user agrees.
