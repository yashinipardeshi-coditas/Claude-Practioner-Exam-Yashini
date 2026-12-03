import pytest

from app import rules
from app.errors import ConflictError, NotFoundError, ValidationError
from app.services import incidents, timeline
from tests.conftest import T0, at


def _create(conn, service_id, **over):
    args = dict(title="T", description="d", severity="SEV2", service_id=service_id,
                actor="alice", now=T0)
    args.update(over)
    return incidents.create_incident(conn, args["title"], args["description"],
                                     args["severity"], args["service_id"],
                                     args["actor"], args["now"])


def test_create_happy_path(conn, service_id):
    iid = _create(conn, service_id)
    inc = incidents.get_incident(conn, iid)
    assert inc["status"] == "investigating"
    assert inc["severity"] == "SEV2"
    assert inc["resolved_at"] is None
    assert inc["last_update_at"] == inc["created_at"]
    kinds = [e["kind"] for e in timeline.list_entries(conn, iid)]
    assert kinds == ["created"]


@pytest.mark.parametrize("over", [
    {"title": ""}, {"title": "   "}, {"title": "x" * 121},
    {"description": "x" * 2001}, {"severity": "SEV9"}, {"severity": ""},
])
def test_create_validation(conn, service_id, over):
    with pytest.raises(ValidationError):
        _create(conn, service_id, **over)
    assert conn.execute("SELECT COUNT(*) FROM incidents").fetchone()[0] == 0


def test_create_unknown_service(conn):
    with pytest.raises((ValidationError, NotFoundError)):
        _create(conn, 999)


def test_get_missing_incident(conn):
    with pytest.raises(NotFoundError):
        incidents.get_incident(conn, 999)


def test_list_newest_first_with_service_and_overdue(conn, service_id):
    old = _create(conn, service_id, title="old", now=at(0))
    new = _create(conn, service_id, title="new", now=at(10))
    rows = incidents.list_incidents(conn, now=at(11))
    assert [r["id"] for r in rows] == [new, old]
    assert rows[0]["service_name"] == "checkout-api" or rows[0]["name"] == "checkout-api"
    assert "overdue" in rows[0]


def test_list_overdue_flag(conn, service_id):
    iid = _create(conn, service_id, severity="SEV1", now=T0)
    assert incidents.list_incidents(conn, now=at(15))[0]["overdue"] is False
    assert incidents.list_incidents(conn, now=at(16))[0]["overdue"] is True
    assert iid


def test_list_filters(conn, service_id):
    a = _create(conn, service_id, severity="SEV1", now=at(0))
    b = _create(conn, service_id, severity="SEV2", now=at(1))
    incidents.change_status(conn, b, "identified", "x", at(2))
    ids = lambda **kw: {r["id"] for r in incidents.list_incidents(conn, now=at(3), **kw)}
    assert ids(status="investigating") == {a}
    assert ids(status="identified") == {b}
    assert ids(severity="SEV2") == {b}
    assert ids(status="identified", severity="SEV1") == set()
    assert ids() == {a, b}


def test_list_invalid_filter(conn):
    with pytest.raises(ValidationError):
        incidents.list_incidents(conn, status="bogus", now=T0)
    with pytest.raises(ValidationError):
        incidents.list_incidents(conn, severity="SEV9", now=T0)


@pytest.mark.parametrize("a", rules.STATUSES)
@pytest.mark.parametrize("b", rules.STATUSES)
def test_change_status_matrix(conn, incident_id, a, b):
    """Drive the incident to `a`, then try `a -> b`."""
    path = {"investigating": [], "identified": ["identified"],
            "monitoring": ["identified", "monitoring"],
            "resolved": ["identified", "resolved"]}[a]
    for i, s in enumerate(path, start=1):
        incidents.change_status(conn, incident_id, s, "x", at(i))
    before = len(timeline.list_entries(conn, incident_id))
    if rules.can_transition(a, b):
        incidents.change_status(conn, incident_id, b, "x", at(10))
        assert incidents.get_incident(conn, incident_id)["status"] == b
        assert len(timeline.list_entries(conn, incident_id)) == before + 1
    else:
        with pytest.raises(ConflictError):
            incidents.change_status(conn, incident_id, b, "x", at(10))
        assert incidents.get_incident(conn, incident_id)["status"] == a
        assert len(timeline.list_entries(conn, incident_id)) == before


def test_change_status_unknown_value(conn, incident_id):
    with pytest.raises((ValidationError, ConflictError)):
        incidents.change_status(conn, incident_id, "exploded", "x", at(1))


def test_change_status_missing_incident(conn):
    with pytest.raises(NotFoundError):
        incidents.change_status(conn, 999, "identified", "x", T0)


def test_resolve_sets_and_reopen_clears_resolved_at(conn, incident_id):
    incidents.change_status(conn, incident_id, "identified", "x", at(1))
    incidents.change_status(conn, incident_id, "resolved", "x", at(5))
    assert incidents.get_incident(conn, incident_id)["resolved_at"] is not None
    incidents.change_status(conn, incident_id, "investigating", "x", at(6))
    assert incidents.get_incident(conn, incident_id)["resolved_at"] is None


def test_status_change_timeline_detail(conn, incident_id):
    incidents.change_status(conn, incident_id, "identified", "bob", at(1))
    last = timeline.list_entries(conn, incident_id)[-1]
    assert last["kind"] == "status_change"
    assert last["actor"] == "bob"
    assert "investigating" in last["detail"] and "identified" in last["detail"]
