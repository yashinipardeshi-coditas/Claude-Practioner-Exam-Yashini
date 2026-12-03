"""Postmortem: save/get, only allowed when incident is resolved."""
from app import db, rules
from app.errors import ConflictError
from app.services import incidents, timeline


def save_postmortem(conn, incident_id, summary, root_cause, impact, lessons, actor, now):
    inc = incidents.get_incident(conn, incident_id)
    if inc["status"] != "resolved":
        raise ConflictError("A postmortem can only be written once the incident is resolved.")
    values = (
        rules.require_text(summary, "summary", 4000),
        rules.require_text(root_cause, "root_cause", 4000),
        rules.require_text(impact, "impact", 4000),
        rules.require_text(lessons, "lessons", 4000),
    )
    with db.transaction(conn):
        conn.execute(
            "INSERT INTO postmortems(incident_id, summary, root_cause, impact, lessons)"
            " VALUES (?, ?, ?, ?, ?) ON CONFLICT(incident_id) DO UPDATE SET"
            " summary=excluded.summary, root_cause=excluded.root_cause,"
            " impact=excluded.impact, lessons=excluded.lessons",
            (incident_id, *values))
        timeline.append(conn, incident_id, "postmortem_saved", actor, "Postmortem saved", now)


def get_postmortem(conn, incident_id):
    return conn.execute("SELECT * FROM postmortems WHERE incident_id = ?",
                        (incident_id,)).fetchone()
