"""Participant entity: add participant, enforce single IC."""
from app import db, rules
from app.errors import ConflictError
from app.services import incidents, timeline


def add_participant(conn, incident_id, name, role, actor, now):
    inc = incidents.get_incident(conn, incident_id)
    if rules.is_locked_for_updates(inc["status"]):
        raise ConflictError("Incident is resolved; participants can no longer be added.")
    name = rules.require_text(name, "name", 80)
    role = rules.require_choice(role, "role", rules.ROLES)
    with db.transaction(conn):
        previous = None
        if role == "IC":
            previous = conn.execute(
                "SELECT id, name FROM participants WHERE incident_id = ? AND role = 'IC'",
                (incident_id,)).fetchone()
            if previous:
                conn.execute("UPDATE participants SET role = 'responder' WHERE id = ?",
                             (previous["id"],))
        pid = conn.execute(
            "INSERT INTO participants(incident_id, name, role, joined_at) VALUES (?, ?, ?, ?)",
            (incident_id, name, role, db.to_iso(now))).lastrowid
        if previous:
            timeline.append(conn, incident_id, "ic_changed", actor,
                            f"{previous['name']} -> {name}", now)
        else:
            timeline.append(conn, incident_id, "participant_added", actor,
                            f"{name} joined as {role}", now)
    return pid


def list_participants(conn, incident_id):
    return conn.execute("SELECT * FROM participants WHERE incident_id = ? ORDER BY id",
                        (incident_id,)).fetchall()
