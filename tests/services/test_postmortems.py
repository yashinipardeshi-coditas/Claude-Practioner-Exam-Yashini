import pytest

from app.errors import ConflictError, NotFoundError, ValidationError
from app.services import incidents, postmortems, timeline
from tests.conftest import at

F = dict(summary="s", root_cause="rc", impact="i", lessons="l")


def _save(conn, iid, now=at(30), **over):
    f = {**F, **over}
    postmortems.save_postmortem(conn, iid, f["summary"], f["root_cause"], f["impact"],
                                f["lessons"], "alice", now)


@pytest.mark.parametrize("status_path", [[], ["identified"], ["identified", "monitoring"]])
def test_rejected_while_open(conn, incident_id, status_path):
    for i, s in enumerate(status_path, start=1):
        incidents.change_status(conn, incident_id, s, "x", at(i))
    with pytest.raises(ConflictError):
        _save(conn, incident_id)
    assert postmortems.get_postmortem(conn, incident_id) is None


def test_save_when_resolved(conn, resolved_incident_id):
    _save(conn, resolved_incident_id)
    pm = postmortems.get_postmortem(conn, resolved_incident_id)
    assert (pm["summary"], pm["root_cause"], pm["impact"], pm["lessons"]) == ("s", "rc", "i", "l")
    assert timeline.list_entries(conn, resolved_incident_id)[-1]["kind"] == "postmortem_saved"


def test_second_save_overwrites_and_logs_again(conn, resolved_incident_id):
    _save(conn, resolved_incident_id)
    _save(conn, resolved_incident_id, summary="new", now=at(40))
    assert postmortems.get_postmortem(conn, resolved_incident_id)["summary"] == "new"
    assert conn.execute("SELECT COUNT(*) FROM postmortems").fetchone()[0] == 1
    kinds = [e["kind"] for e in timeline.list_entries(conn, resolved_incident_id)]
    assert kinds.count("postmortem_saved") == 2


@pytest.mark.parametrize("field", F)
@pytest.mark.parametrize("bad", ["", "   ", "x" * 4001])
def test_field_validation(conn, resolved_incident_id, field, bad):
    with pytest.raises(ValidationError):
        _save(conn, resolved_incident_id, **{field: bad})
    assert postmortems.get_postmortem(conn, resolved_incident_id) is None


def test_get_none_and_missing_incident(conn, incident_id):
    assert postmortems.get_postmortem(conn, incident_id) is None
    with pytest.raises(NotFoundError):
        _save(conn, 999)


def test_reopen_blocks_editing_keeps_data(conn, resolved_incident_id):
    _save(conn, resolved_incident_id)
    incidents.change_status(conn, resolved_incident_id, "investigating", "x", at(50))
    with pytest.raises(ConflictError):
        _save(conn, resolved_incident_id, summary="edit", now=at(51))
    assert postmortems.get_postmortem(conn, resolved_incident_id)["summary"] == "s"
