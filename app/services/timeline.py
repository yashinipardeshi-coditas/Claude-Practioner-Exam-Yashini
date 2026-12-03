"""TimelineEntry: append-only writes and reads (no update/delete)."""
from app import db
from app.errors import ValidationError

KINDS = ("created", "status_change", "participant_added", "ic_changed", "update",
         "action_added", "action_done", "action_reopened", "postmortem_saved")


def append(conn, incident_id, kind, actor, detail, now):
    if kind not in KINDS:
        raise ValidationError(f"Unknown timeline kind '{kind}'.", "kind")
    cur = conn.execute(
        "INSERT INTO timeline_entries(incident_id, kind, actor, detail, created_at)"
        " VALUES (?, ?, ?, ?, ?)",
        (incident_id, kind, (actor or "").strip() or "system", detail, db.to_iso(now)))
    return cur.lastrowid


def list_entries(conn, incident_id):
    return conn.execute(
        "SELECT * FROM timeline_entries WHERE incident_id = ? ORDER BY created_at, id",
        (incident_id,)).fetchall()
