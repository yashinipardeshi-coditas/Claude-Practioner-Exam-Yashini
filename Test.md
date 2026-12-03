# Test.md – IncidentHub Test Plan

Sources: `requirements.md` (FR1–FR6, NFRs, section 7 acceptance criteria, section 9 rules, section 10 metrics) and `PLAN.md` (milestones M1–M7).

## 1. Test Strategy

**Approach.** Tests come first in every milestone (CLAUDE.md): write the failing test, then the code. Each milestone is done only when its tests pass and its PLAN.md box is ticked.

| Layer | Scope | Tooling | Target |
|---|---|---|---|
| Unit | Pure functions in `rules.py` (status transitions, update cadence/overdue), validators | `pytest` | Fast, no DB, no HTTP |
| Service | `app/services/*` and `metrics.py` against an in-memory/temp SQLite DB | `pytest` + fixture | Data rules: single IC, append-only timeline, resolved_at, counts, MTTA/MTTR |
| Route (integration) | FastAPI routers through HTTP, including templates and redirects | `fastapi.testclient.TestClient` | Status codes, validation errors, rendered content |
| Manual / E2E | Full user journey in a browser | Browser against `uvicorn` | Acceptance criterion: create incident → saved postmortem via the UI |

**Principles**
- Every flow gets a happy-path test and the key validation failures (empty title, invalid severity/status/role, missing fields).
- Business rules are tested as pure functions, with time passed in as an argument (no `datetime.now()` inside rules), so tests are deterministic.
- Each test gets a fresh temp SQLite file via a fixture, so tests are isolated and order-independent.
- Timeline is append-only: tests assert that state changes add exactly one row, and that no UPDATE/DELETE on `timeline_entries` exists in the code.
- Out of scope (not tested): auth, notifications, integrations, real-time updates, attachments.

**Layout** (mirrors `app/`, per CLAUDE.md)
```
tests/
  conftest.py              # temp DB fixture, TestClient, factory helpers
  test_db.py               # M1
  test_main.py             # M1 health
  test_rules.py            # M2, M4
  test_services_catalog.py # M2
  test_incidents.py        # M2
  test_participants.py     # M3
  test_updates.py          # M4
  test_timeline.py         # M4
  test_actions.py          # M5
  test_postmortem.py       # M6
  test_metrics.py          # M6
```

## 2. Test Cases Mapped to Acceptance Criteria

IDs: `TC-<area>-nn`. Type: U = unit, S = service, R = route.

### M1 – Scaffolding and schema (NFR: schema auto-created, persistence)
| ID | Case | Type | Expected |
|---|---|---|---|
| TC-DB-01 | Init schema on empty DB | S | All 7 tables exist (`incidents`, `services`, `participants`, `updates`, `timeline_entries`, `actions`, `postmortems`) |
| TC-DB-02 | Init schema twice | S | Idempotent, no error, no data loss |
| TC-DB-03 | Data persists across connections | S | Row inserted is readable from a new connection to the same file |
| TC-APP-01 | `GET /` on fresh app | R | 200 (health) |

### M2 – Incidents, services, status transitions (FR1, FR2)
| ID | Case | Type | Expected |
|---|---|---|---|
| TC-RUL-01 | Allowed transitions: investigating→identified→monitoring→resolved | U | Each allowed |
| TC-RUL-02 | Reopen: resolved→investigating | U | Allowed |
| TC-RUL-03 | Disallowed transitions (e.g. investigating→resolved skip, resolved→monitoring) | U | Rejected. **Confirm with `rules.py`/ARCHITECTURE.md whether skipping forward is allowed** |
| TC-RUL-04 | Unknown status value | U | Rejected |
| TC-SVC-01 | `POST /services` valid name | R | Service created, listed on `GET /services` |
| TC-SVC-02 | Empty or duplicate service name | R | 400/422 with clear message |
| TC-INC-01 | Create incident with all fields | R | Redirect to detail; status `investigating`; `created_at` set |
| TC-INC-02 | Empty title / whitespace title | R | Error message, nothing saved |
| TC-INC-03 | Invalid severity (e.g. `SEV9`) | R | Error message |
| TC-INC-04 | Unknown `service_id` | R | Error message |
| TC-INC-05 | Over-long title/description | R | Error message (length validation) |
| TC-INC-06 | List ordered newest first | R | Order by `created_at` desc |
| TC-INC-07 | Filter by status; by severity; by both | R | Only matching rows |
| TC-INC-08 | Filter with invalid value | R | Error or empty list, no 500 |
| TC-INC-09 | Detail page for missing id | R | 404 |
| TC-INC-10 | Detail page shows info, participants, updates, timeline, actions, postmortem | R | All sections present |
| TC-STA-01 | `POST /incidents/{id}/status` valid change | R | Status updated; one timeline entry appended |
| TC-STA-02 | Invalid status / illegal transition | R | Error; status unchanged; no timeline entry |
| TC-STA-03 | Resolve | R | `resolved_at` set |
| TC-STA-04 | Reopen resolved incident | R | Status `investigating`; timeline entry appended. **Confirm whether `resolved_at` is cleared** |

### M3 – Participants and single-IC rule (FR3; AC: only one commander)
| ID | Case | Type | Expected |
|---|---|---|---|
| TC-PAR-01 | Add participant with name + valid role | R | Saved, shown on detail |
| TC-PAR-02 | Each of IC/ops/comms/scribe/responder | S | All accepted |
| TC-PAR-03 | Empty name / invalid role | R | Error; nothing saved |
| TC-PAR-04 | Add first IC | S | Exactly one IC |
| TC-PAR-05 | Add second IC | S | Previous IC replaced; still exactly one IC (**AC**) |
| TC-PAR-06 | IC assigned on incident A does not affect incident B | S | Independent per incident |
| TC-PAR-07 | Participant on missing incident | R | 404 |
| TC-PAR-08 | IC replacement is recorded | S | Timeline entry appended (state change). **Confirm against ARCHITECTURE.md** |

### M4 – Updates, timeline, overdue cadence (FR4; Business rules §9)
| ID | Case | Type | Expected |
|---|---|---|---|
| TC-UPD-01 | Post update with author + message | R | Saved with timestamp; shown on detail |
| TC-UPD-02 | Empty author or message | R | Error; nothing saved |
| TC-UPD-03 | Update on missing incident | R | 404 |
| TC-UPD-04 | Update appends timeline entry | S | Exactly one `timeline_entries` row |
| TC-TML-01 | Timeline mixes updates and status changes | S | Chronological order |
| TC-TML-02 | Append-only | S | No code path updates/deletes `timeline_entries` (grep/AST test) and counts only grow |
| TC-CAD-01 | SEV1 overdue at >15m, not at ≤15m | U | Boundary: 15m not overdue, 15m01s overdue |
| TC-CAD-02 | SEV2 30m, SEV3 60m thresholds | U | Same boundary behavior |
| TC-CAD-03 | SEV4 never overdue | U | Always false |
| TC-CAD-04 | Resolved incident never overdue | U | Always false |
| TC-CAD-05 | No updates yet | U | Measure from `created_at` (**confirm**) |
| TC-CAD-06 | Overdue badge on list/detail | R | Badge shown only when overdue |

### M5 – Actions (FR5)
| ID | Case | Type | Expected |
|---|---|---|---|
| TC-ACT-01 | Add action with description + owner | R | Saved, `done=0` |
| TC-ACT-02 | Add action with due date; without | R | Both OK |
| TC-ACT-03 | Missing description/owner | R | Error |
| TC-ACT-04 | Invalid due date format | R | Error |
| TC-ACT-05 | Toggle open→done→open | R | `done` flips each time |
| TC-ACT-06 | Toggle missing action id | R | 404 |
| TC-ACT-07 | Detail shows open vs done counts | R | Counts correct after add/toggle |
| TC-ACT-08 | Action add/toggle appears on timeline | S | Entry appended (state change; **confirm**) |

### M6 – Postmortem and metrics (FR6; AC: postmortem rejected on unresolved)
| ID | Case | Type | Expected |
|---|---|---|---|
| TC-PM-01 | Save postmortem on resolved incident | R | Saved; shown on detail (**AC**) |
| TC-PM-02 | Save on investigating/identified/monitoring | R | Rejected with clear error; nothing saved (**AC**) |
| TC-PM-03 | `GET /incidents/{id}/postmortem` on unresolved | R | Rejected or not editable |
| TC-PM-04 | Edit existing postmortem | R | Fields updated (upsert, one row) |
| TC-PM-05 | Empty required fields | R | Error |
| TC-PM-06 | Reopen after postmortem saved | R | Postmortem retained but not editable until resolved again (**confirm**) |
| TC-MET-01 | Open incidents by severity | S | Counts exclude resolved |
| TC-MET-02 | Overdue count | S | Uses cadence rule |
| TC-MET-03 | Open actions | S | Only `done=0` |
| TC-MET-04 | MTTA | S | Mean(creation → first update); incidents with no update excluded |
| TC-MET-05 | MTTR | S | Mean(creation → `resolved_at`); unresolved excluded |
| TC-MET-06 | Empty DB | S/R | Zeros/“n/a”, no division-by-zero; `GET /metrics` returns 200 |

### M7 – Polish and wrap-up (NFRs, §7)
| ID | Case | Type | Expected |
|---|---|---|---|
| TC-E2E-01 | Journey: create service → create incident → add IC → post update → add action → resolve → save postmortem | R | All steps succeed; timeline has all entries (**AC: UI to postmortem**) |
| TC-NFR-01 | README has setup, run, test instructions | Manual | Present |
| TC-NFR-02 | Full `pytest -q` | Auto | All pass (**AC**) |
| TC-NFR-03 | `sessions/sess*.md` exist and are committed | Manual | One per milestone (**AC**) |
| TC-NFR-04 | SQL uses parameters only | Review | No string-formatted SQL |

### Acceptance criteria traceability (requirements.md §7)
| Acceptance criterion | Test cases |
|---|---|
| Create incident → saved postmortem entirely via UI | TC-E2E-01, Manual MT-01 |
| Postmortem rejected on unresolved incidents | TC-PM-02, TC-PM-03, MT-05 |
| Only one commander per incident | TC-PAR-04, TC-PAR-05, TC-PAR-06, MT-03 |
| `pytest` passes | TC-NFR-02 |
| Session exports committed in `sessions/` | TC-NFR-03 |

### Functional requirement coverage
| Requirement | Test cases |
|---|---|
| FR1 Declare/view | TC-INC-01…10, TC-SVC-01…02 |
| FR2 Lifecycle | TC-RUL-01…04, TC-STA-01…04 |
| FR3 People | TC-PAR-01…08 |
| FR4 Updates | TC-UPD-01…04, TC-TML-01…02 |
| FR5 Actions | TC-ACT-01…08 |
| FR6 Postmortem | TC-PM-01…06 |
| §9 Rules | TC-CAD-01…06, TC-TML-02 |
| §10 Metrics | TC-MET-01…06 |

## 3. How to Run

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

pytest -q                               # whole suite
pytest tests/test_rules.py -q           # one file
pytest -k "postmortem" -q               # by keyword
pytest tests/test_participants.py::test_second_ic_replaces_first   # single test
pytest -x --lf                          # stop on first failure / rerun last failures
pytest --cov=app --cov-term-missing -q  # coverage (needs pytest-cov, see below)
```

Notes
- Tests use a temp SQLite DB via fixture; they never touch the dev database file.
- Coverage needs `pytest-cov`. Adding it is a new dependency, so add it to `requirements.txt` only with a stated reason (coverage reporting for the goals below).
- Manual runs: `uvicorn app.main:app --reload`, then open http://127.0.0.1:8000.
- Per milestone: run the new tests and see them fail (red), implement, see them pass (green), run the full suite, tick PLAN.md, export the session.

## 4. Coverage Goals

| Area | Line coverage goal | Notes |
|---|---|---|
| `app/rules.py` | **100%** (branch too) | Pure functions; every transition and threshold boundary |
| `app/services/*`, `app/metrics.py` | **≥ 90%** | All validation failure branches |
| `app/routers/*` | **≥ 85%** | Happy path + 400/404 paths |
| `app/db.py`, `app/errors.py`, `app/main.py` | ≥ 80% | |
| **Overall** | **≥ 85%** | Coverage is a floor, not the goal. Requirement-to-test mapping above matters more |

Non-numeric goals
- Every FR and every acceptance criterion has at least one automated test (see traceability tables).
- Every validation rule in `requirements.md` §4 has a failing-input test.
- No test depends on wall-clock time or test order.
- Suite runtime under about 10 seconds.

## 5. Manual Test Scenarios

Run against `uvicorn app.main:app --reload` with a fresh DB (delete the SQLite file first).

**MT-01 – Full journey (primary acceptance)**
1. Open `/services`, create service “checkout-api”.
2. On `/`, create incident: title “Checkout 500s”, description, SEV1, service checkout-api. Expect redirect to the detail page, status `investigating`.
3. Add participant “Asha” as IC, and “Ben” as ops.
4. Post an update as Asha: “Investigating DB connections”.
5. Change status to `identified`, then `monitoring`.
6. Add action “Increase pool size”, owner Ben, due date. Mark it done. Check counts: 0 open / 1 done.
7. Change status to `resolved`. Check `resolved_at` is shown.
8. Open the postmortem page, fill all four fields, save.
9. Return to the detail page. Postmortem is shown and the timeline lists every step in order.

**MT-02 – Validation messages.** Submit the create form with an empty title, then an invalid severity (edit the form value in dev tools). Expect clear errors and no incident created. Repeat for empty participant name, empty update message, and invalid due date.

**MT-03 – Single IC.** Add IC “Asha”, then IC “Ben”. Only Ben is IC, and Asha is no longer listed as IC.

**MT-04 – Status lifecycle and reopen.** Resolve an incident, then reopen it. Status is `investigating`. Confirm the timeline records both changes. Attempt an illegal transition by posting a crafted status value. Expect an error and no change.

**MT-05 – Postmortem gate.** On an unresolved incident, open `/incidents/{id}/postmortem` and try to save. Expect rejection. Resolve it, then save successfully. Reopen it and confirm the postmortem is not editable.

**MT-06 – Overdue badge.** Create SEV1 and SEV2 incidents. To avoid waiting, temporarily edit `created_at` in SQLite to 20 minutes ago, or use the app's clock override if one exists. SEV1 shows overdue, SEV2 does not. Post an update and the badge clears. A SEV4 incident never shows overdue.

**MT-07 – Filters and ordering.** Create 4 incidents with mixed severities and statuses. Filter by status, by severity and by both. Results are correct and newest first. Clear filters to see all.

**MT-08 – Metrics.** Open `/metrics` on an empty DB (no errors). Then with data from MT-01, MT-06 and MT-07, verify open-by-severity, overdue count, open actions, MTTA and MTTR against values calculated by hand.

**MT-09 – Persistence.** Stop and restart uvicorn. Incidents, timeline, actions and postmortem are all still there.

**MT-10 – Edge input.** Very long title and description, HTML/script in text fields (`<script>alert(1)</script>`; it must render escaped), unicode names, non-existent ids in URLs (404, not 500).

## 6. Exit Criteria
- All automated tests pass (`pytest -q`) with the coverage goals in section 4 met.
- Manual scenarios MT-01 to MT-10 pass, or any failures are logged with owner.
- All PLAN.md milestones M1–M7 ticked and one `sessions/sessN.md` committed per milestone.
- Items marked **confirm** are resolved against `ARCHITECTURE.md` and the test cases updated.
