# Spec: services/participants.py (Participant)

**Purpose:** who is on the incident.

**Interface**
- `add_participant(conn, incident_id, name, role, actor, now) -> int`: name 1-80, role valid. Rejected with `ConflictError` if incident resolved.
- `list_participants(conn, incident_id) -> list[Row]`.

**Single IC (decided: replace):** adding role `IC` when an IC exists demotes the previous IC to `responder` then inserts the new IC, in one transaction; appends `ic_changed` ("A -> B"). Otherwise appends `participant_added`.

**Tests first:** add each role; second IC replaces first (exactly one IC afterward, old one is responder); blank name rejected; resolved incident rejected; timeline entries correct.
