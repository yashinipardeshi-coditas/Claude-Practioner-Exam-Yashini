"""Aggregate queries for the metrics page."""
from app import db, rules


def _mean_minutes(pairs):
    deltas = [(db.from_iso(b) - db.from_iso(a)).total_seconds() / 60 for a, b in pairs]
    return round(sum(deltas) / len(deltas), 1) if deltas else None


def compute_metrics(conn, now):
    open_by_severity = {s: 0 for s in rules.SEVERITIES}
    overdue = 0
    for r in conn.execute("SELECT severity, status, last_update_at FROM incidents"
                          " WHERE status != 'resolved'"):
        open_by_severity[r["severity"]] += 1
        if rules.is_overdue(r["severity"], r["status"], db.from_iso(r["last_update_at"]), now):
            overdue += 1
    open_actions = conn.execute(
        "SELECT COUNT(*) FROM actions WHERE status = 'open'").fetchone()[0]
    mtta = conn.execute(
        "SELECT i.created_at, MIN(u.created_at) FROM incidents i"
        " JOIN updates u ON u.incident_id = i.id GROUP BY i.id").fetchall()
    mttr = conn.execute(
        "SELECT created_at, resolved_at FROM incidents"
        " WHERE status = 'resolved' AND resolved_at IS NOT NULL").fetchall()
    return {
        "open_by_severity": open_by_severity,
        "overdue_count": overdue,
        "open_actions": open_actions,
        "mtta_minutes": _mean_minutes([tuple(r) for r in mtta]),
        "mttr_minutes": _mean_minutes([tuple(r) for r in mttr]),
    }
