import pytest

from app.errors import NotFoundError, ValidationError
from app.services import actions, timeline
from tests.conftest import at


def test_add_without_and_with_due(conn, incident_id):
    a = actions.add_action(conn, incident_id, "Fix pool", "Ben", None, "x", at(1))
    b = actions.add_action(conn, incident_id, "Add alert", "Ben", "2026-02-01", "x", at(2))
    rows = {r["id"]: r for r in actions.list_actions(conn, incident_id)}
    assert rows[a]["due"] is None and rows[a]["status"] == "open"
    assert rows[b]["due"] == "2026-02-01"
    assert timeline.list_entries(conn, incident_id)[-1]["kind"] == "action_added"


@pytest.mark.parametrize("desc,owner,due", [
    ("", "Ben", None), ("  ", "Ben", None), ("x" * 301, "Ben", None),
    ("d", "", None), ("d", "x" * 81, None),
    ("d", "Ben", "01/02/2026"), ("d", "Ben", "2026-13-45"), ("d", "Ben", "tomorrow"),
])
def test_add_validation(conn, incident_id, desc, owner, due):
    with pytest.raises(ValidationError):
        actions.add_action(conn, incident_id, desc, owner, due, "x", at(1))
    assert actions.list_actions(conn, incident_id) == []


def test_toggle_both_ways(conn, incident_id):
    a = actions.add_action(conn, incident_id, "d", "Ben", None, "x", at(1))
    actions.toggle_action(conn, a, "x", at(2))
    row = actions.list_actions(conn, incident_id)[0]
    assert row["status"] == "done" and row["completed_at"] is not None
    assert timeline.list_entries(conn, incident_id)[-1]["kind"] == "action_done"
    actions.toggle_action(conn, a, "x", at(3))
    row = actions.list_actions(conn, incident_id)[0]
    assert row["status"] == "open" and row["completed_at"] is None
    assert timeline.list_entries(conn, incident_id)[-1]["kind"] == "action_reopened"


def test_counts(conn, incident_id):
    assert actions.count_actions(conn, incident_id) == {"open": 0, "done": 0}
    a = actions.add_action(conn, incident_id, "1", "Ben", None, "x", at(1))
    actions.add_action(conn, incident_id, "2", "Ben", None, "x", at(1))
    actions.toggle_action(conn, a, "x", at(2))
    assert actions.count_actions(conn, incident_id) == {"open": 1, "done": 1}


def test_allowed_on_resolved_incident(conn, resolved_incident_id):
    a = actions.add_action(conn, resolved_incident_id, "follow up", "Ben", None, "x", at(20))
    actions.toggle_action(conn, a, "x", at(21))
    assert actions.count_actions(conn, resolved_incident_id)["done"] == 1


def test_unknown_ids(conn):
    with pytest.raises(NotFoundError):
        actions.toggle_action(conn, 999, "x", at(1))
    with pytest.raises(NotFoundError):
        actions.add_action(conn, 999, "d", "o", None, "x", at(1))
