import sqlite3

import pytest

from app.errors import ValidationError
from app.services import timeline
from tests.conftest import at

KINDS = ["created", "status_change", "participant_added", "ic_changed", "update",
         "action_added", "action_done", "action_reopened", "postmortem_saved"]


def test_ordering_by_time_then_id(conn, incident_id):
    timeline.append(conn, incident_id, "update", "a", "late", at(5))
    timeline.append(conn, incident_id, "update", "a", "tie1", at(2))
    timeline.append(conn, incident_id, "update", "a", "tie2", at(2))
    details = [e["detail"] for e in timeline.list_entries(conn, incident_id)]
    assert details[-3:] == ["tie1", "tie2", "late"]


@pytest.mark.parametrize("kind", KINDS)
def test_known_kinds_accepted(conn, incident_id, kind):
    timeline.append(conn, incident_id, kind, "a", "d", at(1))


def test_unknown_kind_rejected(conn, incident_id):
    with pytest.raises((ValidationError, ValueError)):
        timeline.append(conn, incident_id, "bogus", "a", "d", at(1))


def test_blank_actor_defaults_to_system(conn, incident_id):
    timeline.append(conn, incident_id, "update", "", "d", at(1))
    assert timeline.list_entries(conn, incident_id)[-1]["actor"] == "system"


def test_no_update_or_delete_api():
    public = {n for n in dir(timeline) if not n.startswith("_")}
    assert not {n for n in public if n.startswith(("update", "delete", "edit", "remove"))}


def test_direct_sql_blocked(conn, incident_id):
    with pytest.raises(sqlite3.DatabaseError):
        conn.execute("UPDATE timeline_entries SET detail='x'")
    with pytest.raises(sqlite3.DatabaseError):
        conn.execute("DELETE FROM timeline_entries")


def test_timeline_only_written_via_timeline_service():
    """No app code issues UPDATE/DELETE against timeline_entries."""
    import pathlib, re
    for f in pathlib.Path("app").rglob("*.py"):
        text = f.read_text()
        assert not re.search(r"(UPDATE|DELETE\s+FROM)\s+timeline_entries", text, re.I), f
