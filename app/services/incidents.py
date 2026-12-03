"""Incident entity: create, list/filter, get, change status."""
from app import db, rules
from app.errors import NotFoundError, ValidationError
from app.services import timeline

_SELECT = ("SELECT i.*, s.name AS service_name FROM incidents i"
           " JOIN services s ON s.id = i.service_id")


def create_incident(conn, title, description, severity, service_id, actor, now):
    title = rules.require_text(title, "title", 120)
    description = rules.require_text(description, "description", 2000, required=False)
    severity = rules.require_choice(severity, "severity", rules.SEVERITIES)
    if conn.execute("SELECT 1 FROM services WHERE id = ?", (service_id,)).fetchone() is None:
        raise ValidationError("Selected service does not exist.", "service_id")
    ts = db.to_iso(now)
    with db.transaction(conn):
        iid = conn.execute(
            "INSERT INTO incidents(title, description, severity, status, service_id,"
            " created_at, last_update_at) VALUES (?, ?, ?, 'investigating', ?, ?, ?)",
            (title, description, severity, service_id, ts, ts)).lastrowid
        timeline.append(conn, iid, "created", actor, f"Incident declared ({severity}): {title}", now)
    return iid


def list_incidents(conn, status=None, severity=None, now=None):
    if status:
        rules.require_choice(status, "status", rules.STATUSES)
    if severity:
        rules.require_choice(severity, "severity", rules.SEVERITIES)
    now = now or db.utcnow()
    sql, params = _SELECT + " WHERE 1=1", []
    if status:
        sql += " AND i.status = ?"
        params.append(status)
    if severity:
        sql += " AND i.severity = ?"
        params.append(severity)
    sql += " ORDER BY i.created_at DESC, i.id DESC"
    result = []
    for row in conn.execute(sql, params).fetchall():
        item = dict(row)
        item["overdue"] = rules.is_overdue(
            row["severity"], row["status"], db.from_iso(row["last_update_at"]), now)
        result.append(item)
    return result


def get_incident(conn, incident_id):
    row = conn.execute(_SELECT + " WHERE i.id = ?", (incident_id,)).fetchone()
    if row is None:
        raise NotFoundError(f"Incident {incident_id} not found.")
    return row


def change_status(conn, incident_id, new_status, actor, now):
    inc = get_incident(conn, incident_id)
    rules.require_choice(new_status, "status", rules.STATUSES)
    rules.validate_transition(inc["status"], new_status)
    resolved_at = db.to_iso(now) if new_status == "resolved" else None
    with db.transaction(conn):
        conn.execute("UPDATE incidents SET status = ?, resolved_at = ? WHERE id = ?",
                     (new_status, resolved_at, incident_id))
        timeline.append(conn, incident_id, "status_change", actor,
                        f"{inc['status']} -> {new_status}", now)
