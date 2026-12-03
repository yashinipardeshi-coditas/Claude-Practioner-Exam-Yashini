import pytest

from app.errors import ConflictError, NotFoundError, ValidationError
from app.services import incidents, timeline, updates
from tests.conftest import T0, at


def test_post_update_happy_path(conn, incident_id):
    updates.post_update(conn, incident_id, "alice", "Looking at DB", at(5))
    ups = updates.list_updates(conn, incident_id)
    assert len(ups) == 1 and ups[0]["author"] == "alice" and ups[0]["message"] == "Looking at DB"
    assert timeline.list_entries(conn, incident_id)[-1]["kind"] == "update"


def test_updates_listed_ascending(conn, incident_id):
    updates.post_update(conn, incident_id, "a", "first", at(1))
    updates.post_update(conn, incident_id, "a", "second", at(2))
    assert [u["message"] for u in updates.list_updates(conn, incident_id)] == ["first", "second"]


def test_bumps_last_update_and_clears_overdue(conn, incident_id):
    # SEV1 created at T0: overdue after 15m without an update
    assert incidents.list_incidents(conn, now=at(20))[0]["overdue"] is True
    updates.post_update(conn, incident_id, "a", "hi", at(20))
    assert incidents.get_incident(conn, incident_id)["last_update_at"] != \
        incidents.get_incident(conn, incident_id)["created_at"]
    assert incidents.list_incidents(conn, now=at(25))[0]["overdue"] is False
    assert incidents.list_incidents(conn, now=at(36))[0]["overdue"] is True


@pytest.mark.parametrize("author,message", [("", "m"), ("a", ""), ("  ", "m"),
                                            ("a", "  "), ("x" * 81, "m"), ("a", "x" * 1001)])
def test_validation(conn, incident_id, author, message):
    with pytest.raises(ValidationError):
        updates.post_update(conn, incident_id, author, message, at(1))
    assert updates.list_updates(conn, incident_id) == []


def test_resolved_rejected(conn, resolved_incident_id):
    with pytest.raises(ConflictError):
        updates.post_update(conn, resolved_incident_id, "a", "late", at(20))


def test_missing_incident(conn):
    with pytest.raises(NotFoundError):
        updates.post_update(conn, 999, "a", "m", T0)
