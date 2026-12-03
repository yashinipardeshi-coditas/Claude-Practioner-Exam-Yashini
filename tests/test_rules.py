from datetime import timedelta

import pytest

from app import rules
from app.errors import ConflictError, ValidationError
from tests.conftest import T0

LEGAL = {
    ("investigating", "identified"), ("identified", "monitoring"),
    ("identified", "resolved"), ("monitoring", "resolved"),
    ("monitoring", "investigating"), ("resolved", "investigating"),
}


def test_constants():
    assert rules.SEVERITIES == ("SEV1", "SEV2", "SEV3", "SEV4")
    assert rules.STATUSES == ("investigating", "identified", "monitoring", "resolved")
    assert rules.ROLES == ("IC", "ops", "comms", "scribe", "responder")
    assert rules.CADENCE_MINUTES == {"SEV1": 15, "SEV2": 30, "SEV3": 60, "SEV4": None}


@pytest.mark.parametrize("a", rules.STATUSES)
@pytest.mark.parametrize("b", rules.STATUSES)
def test_transition_matrix(a, b):
    assert rules.can_transition(a, b) == ((a, b) in LEGAL)


def test_can_transition_unknown_status_false():
    assert rules.can_transition("investigating", "exploded") is False


def test_validate_transition_ok_and_conflict():
    rules.validate_transition("investigating", "identified")
    with pytest.raises(ConflictError):
        rules.validate_transition("investigating", "resolved")
    with pytest.raises(ConflictError):
        rules.validate_transition("monitoring", "monitoring")


@pytest.mark.parametrize("sev,limit", [("SEV1", 15), ("SEV2", 30), ("SEV3", 60)])
def test_overdue_boundary(sev, limit):
    exactly = T0 + timedelta(minutes=limit)
    assert rules.is_overdue(sev, "investigating", T0, exactly) is False
    assert rules.is_overdue(sev, "investigating", T0, exactly + timedelta(seconds=1)) is True


def test_sev4_never_overdue():
    assert rules.is_overdue("SEV4", "investigating", T0, T0 + timedelta(days=30)) is False


def test_resolved_never_overdue():
    assert rules.is_overdue("SEV1", "resolved", T0, T0 + timedelta(days=1)) is False


@pytest.mark.parametrize("status", ["investigating", "identified", "monitoring"])
def test_overdue_applies_to_all_open_statuses(status):
    assert rules.is_overdue("SEV1", status, T0, T0 + timedelta(minutes=16)) is True


def test_is_locked_for_updates():
    assert rules.is_locked_for_updates("resolved") is True
    assert rules.is_locked_for_updates("monitoring") is False


def test_require_text():
    assert rules.require_text("  hi  ", "title", 10) == "hi"
    for bad in ("", "   ", None):
        with pytest.raises(ValidationError):
            rules.require_text(bad, "title", 10)
    with pytest.raises(ValidationError) as e:
        rules.require_text("x" * 11, "title", 10)
    assert e.value.field == "title"
    assert rules.require_text("x" * 10, "title", 10) == "x" * 10


def test_require_choice():
    assert rules.require_choice("SEV1", "severity", rules.SEVERITIES) == "SEV1"
    with pytest.raises(ValidationError):
        rules.require_choice("SEV9", "severity", rules.SEVERITIES)
