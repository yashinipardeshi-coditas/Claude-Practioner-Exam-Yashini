# Spec: rules.py

**Purpose:** pure business rules, no DB or HTTP.

**Interface**
- Constants: `SEVERITIES = (SEV1..SEV4)`, `STATUSES`, `ROLES = (IC, ops, comms, scribe, responder)`.
- `CADENCE_MINUTES = {SEV1:15, SEV2:30, SEV3:60, SEV4:None}`.
- `can_transition(from_status, to_status) -> bool`.
- `validate_transition(from_status, to_status)` raises `ConflictError`.
- `is_overdue(severity, status, last_update_at, now) -> bool`.
- `is_locked_for_updates(status) -> bool` (True when `resolved`).
- `require_text(value, field, max_len)` returns stripped text or raises `ValidationError`.
- `require_choice(value, field, allowed)`.

**Transitions:** investigating->identified; identified->monitoring; identified->resolved; monitoring->resolved; monitoring->investigating; resolved->investigating. Same-status and all others rejected.

**Overdue:** false if resolved or SEV4; else `now - last_update_at > cadence` (strictly greater).

**Tests first:** full transition matrix; overdue at exactly the limit (false) and one second over (true) for SEV1-3; SEV4 never; resolved never; blank/too-long text rejected.
