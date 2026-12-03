"""Update entity: post updates and bump last_update_at."""
from app import db, rules
from app.errors import ConflictError
from app.services import incidents, timeline


def post_update(conn, incident_id, author, message, now):
    inc = incidents.get_incident(conn, incident_id)
    if rules.is_locked_for_updates(inc["status"]):
        raise ConflictError("Incident is resolved; updates can no longer be posted.")
    author = rules.require_text(author, "author", 80)
    message = rules.require_text(message, "message", 1000)
    ts = db.to_iso(now)
    with db.transaction(conn):
        uid = conn.execute(
            "INSERT INTO updates(incident_id, author, message, created_at) VALUES (?, ?, ?, ?)",
            (incident_id, author, message, ts)).lastrowid
        conn.execute("UPDATE incidents SET last_update_at = ? WHERE id = ?", (ts, incident_id))
        timeline.append(conn, incident_id, "update", author, message, now)
    return uid


def list_updates(conn, incident_id):
    return conn.execute("SELECT * FROM updates WHERE incident_id = ? ORDER BY created_at, id",
                        (incident_id,)).fetchall()
