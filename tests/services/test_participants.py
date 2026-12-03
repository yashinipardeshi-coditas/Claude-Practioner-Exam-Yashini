import pytest

from app import rules
from app.errors import ConflictError, NotFoundError, ValidationError
from app.services import participants, timeline
from tests.conftest import at


def _roles(conn, iid):
    return {p["name"]: p["role"] for p in participants.list_participants(conn, iid)}


@pytest.mark.parametrize("role", rules.ROLES)
def test_add_each_role(conn, incident_id, role):
    participants.add_participant(conn, incident_id, "Asha", role, "alice", at(1))
    assert _roles(conn, incident_id) == {"Asha": role}


def test_non_ic_logs_participant_added(conn, incident_id):
    participants.add_participant(conn, incident_id, "Ben", "ops", "alice", at(1))
    assert timeline.list_entries(conn, incident_id)[-1]["kind"] == "participant_added"


def test_second_ic_replaces_first(conn, incident_id):
    participants.add_participant(conn, incident_id, "Asha", "IC", "x", at(1))
    participants.add_participant(conn, incident_id, "Ben", "IC", "x", at(2))
    roles = _roles(conn, incident_id)
    assert roles == {"Asha": "responder", "Ben": "IC"}
    assert list(roles.values()).count("IC") == 1


def test_ic_change_logged(conn, incident_id):
    participants.add_participant(conn, incident_id, "Asha", "IC", "x", at(1))
    participants.add_participant(conn, incident_id, "Ben", "IC", "x", at(2))
    last = timeline.list_entries(conn, incident_id)[-1]
    assert last["kind"] == "ic_changed"
    assert "Asha" in last["detail"] and "Ben" in last["detail"]


def test_ic_is_per_incident(conn, make_incident):
    a, b = make_incident(), make_incident(title="Other")
    participants.add_participant(conn, a, "Asha", "IC", "x", at(1))
    participants.add_participant(conn, b, "Ben", "IC", "x", at(1))
    assert _roles(conn, a) == {"Asha": "IC"}
    assert _roles(conn, b) == {"Ben": "IC"}


@pytest.mark.parametrize("name,role", [("", "ops"), ("  ", "ops"), ("x" * 81, "ops"),
                                       ("Asha", "boss"), ("Asha", "")])
def test_validation(conn, incident_id, name, role):
    with pytest.raises(ValidationError):
        participants.add_participant(conn, incident_id, name, role, "x", at(1))
    assert participants.list_participants(conn, incident_id) == []


def test_resolved_incident_rejected(conn, resolved_incident_id):
    with pytest.raises(ConflictError):
        participants.add_participant(conn, resolved_incident_id, "A", "ops", "x", at(9))


def test_missing_incident(conn):
    with pytest.raises(NotFoundError):
        participants.add_participant(conn, 999, "A", "ops", "x", at(1))
