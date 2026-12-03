"""Shared exception types: ValidationError, NotFoundError, ConflictError."""


class ValidationError(Exception):
    """Bad user input (HTTP 400)."""

    def __init__(self, message, field=None):
        super().__init__(message)
        self.message = message
        self.field = field


class NotFoundError(Exception):
    """Entity does not exist (HTTP 404)."""


class ConflictError(Exception):
    """Action not allowed in the current state (HTTP 409)."""
