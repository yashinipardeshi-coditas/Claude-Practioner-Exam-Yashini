"""Pure business rules: status transitions, overdue cadence, enums/validation."""
from datetime import timedelta

from app.errors import ConflictError, ValidationError

SEVERITIES = ("SEV1", "SEV2", "SEV3", "SEV4")
STATUSES = ("investigating", "identified", "monitoring", "resolved")
ROLES = ("IC", "ops", "comms", "scribe", "responder")
CADENCE_MINUTES = {"SEV1": 15, "SEV2": 30, "SEV3": 60, "SEV4": None}

_TRANSITIONS = {
    "investigating": {"identified"},
    "identified": {"monitoring", "resolved"},
    "monitoring": {"resolved", "investigating"},
    "resolved": {"investigating"},
}


def can_transition(from_status, to_status):
    return to_status in _TRANSITIONS.get(from_status, ())


def validate_transition(from_status, to_status):
    if not can_transition(from_status, to_status):
        raise ConflictError(f"Cannot change status from '{from_status}' to '{to_status}'.")


def is_overdue(severity, status, last_update_at, now):
    """Unresolved and (now - last_update_at) strictly greater than the cadence."""
    limit = CADENCE_MINUTES.get(severity)
    if status == "resolved" or limit is None:
        return False
    return now - last_update_at > timedelta(minutes=limit)


def is_locked_for_updates(status):
    return status == "resolved"


def require_text(value, field, max_len, required=True):
    text = (value or "").strip()
    label = field.replace("_", " ")
    if required and not text:
        raise ValidationError(f"{label.capitalize()} is required.", field)
    if len(text) > max_len:
        raise ValidationError(f"{label.capitalize()} must be at most {max_len} characters.", field)
    return text


def require_choice(value, field, allowed):
    if value not in allowed:
        raise ValidationError(
            f"Invalid {field.replace('_', ' ')} '{value}'. Allowed: {', '.join(allowed)}.", field)
    return value
