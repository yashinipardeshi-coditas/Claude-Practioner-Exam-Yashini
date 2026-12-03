"""Action entity: add, toggle done/open, counts."""
import re
from datetime import date

from app import db, rules
from app.errors import NotFoundError, ValidationError
from app.services import incidents, timeline


def _parse_due(due):
    due = (due or "").strip()
    if not due:
        return None
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", due):
            raise ValueError
        date.fromisoformat(due)
    except ValueError:
        raise ValidationError("Due date must be a valid date in YYYY-MM-DD format.", "due")
    return due


def add_action(conn, incident_id, description, owner, due, actor, now):
    incidents.get_incident(conn, incident_id)
    description = rules.require_text(description, "description", 300)
    owner = rules.require_text(owner, "owner", 80)
    due = _parse_due(due)
    with db.transaction(conn):
        aid = conn.execute(
            "INSERT INTO actions(incident_id, description, owner, due, status, created_at)"
            " VALUES (?, ?, ?, ?, 'open', ?)",
            (incident_id, description, owner, due, db.to_iso(now))).lastrowid
        timeline.append(conn, incident_id, "action_added", actor,
                        f"{description} (owner: {owner})", now)
    return aid


def toggle_action(conn, action_id, actor, now):
    """Flip open<->done. Returns the owning incident id."""
    row = conn.execute("SELECT * FROM actions WHERE id = ?", (action_id,)).fetchone()
    if row is None:
        raise NotFoundError(f"Action {action_id} not found.")
    done = row["status"] == "open"
    with db.transaction(conn):
        conn.execute("UPDATE actions SET status = ?, completed_at = ? WHERE id = ?",
                     ("done" if done else "open", db.to_iso(now) if done else None, action_id))
        timeline.append(conn, row["incident_id"], "action_done" if done else "action_reopened",
                        actor, row["description"], now)
    return row["incident_id"]


def list_actions(conn, incident_id):
    return conn.execute("SELECT * FROM actions WHERE incident_id = ? ORDER BY id",
                        (incident_id,)).fetchall()


def count_actions(conn, incident_id):
    counts = {"open": 0, "done": 0}
    for r in conn.execute("SELECT status, COUNT(*) AS n FROM actions WHERE incident_id = ?"
                          " GROUP BY status", (incident_id,)):
        counts[r["status"]] = r["n"]
    return counts
