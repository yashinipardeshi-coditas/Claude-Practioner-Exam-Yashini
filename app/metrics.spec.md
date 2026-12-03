# Spec: metrics.py

**Purpose:** aggregate numbers for the metrics page.

**Interface:** `compute_metrics(conn, now) -> dict` with:
- `open_by_severity`: `{SEV1..SEV4: count}` (unresolved only, all four keys always present).
- `overdue_count`: uses `rules.is_overdue`.
- `open_actions`: actions with status open (any incident).
- `mtta_minutes`: mean of (first update - created_at) over incidents with >=1 update; `None` if none.
- `mttr_minutes`: mean of (resolved_at - created_at) over currently resolved incidents; `None` if none.

**Rules:** read-only; minutes rounded to 1 decimal.

**Tests first:** empty DB gives zeros/None; known fixtures give exact MTTA/MTTR; reopened incident excluded from MTTR.
