from app import metrics
from app.services import actions, catalog, incidents, updates
from tests.conftest import at


def test_empty_db(conn):
    m = metrics.compute_metrics(conn, at(0))
    assert m["open_by_severity"] == {"SEV1": 0, "SEV2": 0, "SEV3": 0, "SEV4": 0}
    assert m["overdue_count"] == 0 and m["open_actions"] == 0
    assert m["mtta_minutes"] is None and m["mttr_minutes"] is None


def _mk(conn, sid, sev, now):
    return incidents.create_incident(conn, "t", "d", sev, sid, "x", now)


def test_open_by_severity_excludes_resolved(conn, service_id):
    _mk(conn, service_id, "SEV1", at(0))
    _mk(conn, service_id, "SEV1", at(0))
    _mk(conn, service_id, "SEV3", at(0))
    done = _mk(conn, service_id, "SEV2", at(0))
    incidents.change_status(conn, done, "identified", "x", at(1))
    incidents.change_status(conn, done, "resolved", "x", at(2))
    assert metrics.compute_metrics(conn, at(3))["open_by_severity"] == \
        {"SEV1": 2, "SEV2": 0, "SEV3": 1, "SEV4": 0}


def test_overdue_count(conn, service_id):
    _mk(conn, service_id, "SEV1", at(0))    # overdue at t=20
    _mk(conn, service_id, "SEV2", at(0))    # 30m limit, not overdue
    _mk(conn, service_id, "SEV4", at(0))    # never
    assert metrics.compute_metrics(conn, at(20))["overdue_count"] == 1


def test_open_actions(conn, service_id):
    a, b = _mk(conn, service_id, "SEV1", at(0)), _mk(conn, service_id, "SEV2", at(0))
    x = actions.add_action(conn, a, "1", "o", None, "x", at(1))
    actions.add_action(conn, b, "2", "o", None, "x", at(1))
    actions.toggle_action(conn, x, "x", at(2))
    assert metrics.compute_metrics(conn, at(3))["open_actions"] == 1


def test_mtta_mean_of_first_updates_only(conn, service_id):
    a = _mk(conn, service_id, "SEV1", at(0))
    b = _mk(conn, service_id, "SEV1", at(0))
    _mk(conn, service_id, "SEV1", at(0))            # no update: excluded
    updates.post_update(conn, a, "x", "1", at(10))
    updates.post_update(conn, a, "x", "later", at(50))   # not the first
    updates.post_update(conn, b, "x", "1", at(20))
    assert metrics.compute_metrics(conn, at(60))["mtta_minutes"] == 15.0


def test_mttr_resolved_only_and_reopened_excluded(conn, service_id):
    a, b, c = (_mk(conn, service_id, "SEV1", at(0)) for _ in range(3))
    for iid, t in ((a, 30), (b, 60), (c, 500)):
        incidents.change_status(conn, iid, "identified", "x", at(1))
        incidents.change_status(conn, iid, "resolved", "x", at(t))
    incidents.change_status(conn, c, "investigating", "x", at(501))   # reopened
    assert metrics.compute_metrics(conn, at(600))["mttr_minutes"] == 45.0


def test_rounded_to_one_decimal(conn, service_id):
    a = _mk(conn, service_id, "SEV1", at(0))
    updates.post_update(conn, a, "x", "m", at(0, seconds=20))
    assert metrics.compute_metrics(conn, at(5))["mtta_minutes"] == 0.3
