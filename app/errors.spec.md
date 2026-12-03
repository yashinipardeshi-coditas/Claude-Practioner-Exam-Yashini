# Spec: errors.py

**Purpose:** shared exception types so services raise and routers translate.

**Interface**
- `ValidationError(message, field=None)` -> HTTP 400, re-render form with message.
- `NotFoundError(message)` -> HTTP 404.
- `ConflictError(message)` -> HTTP 409 (illegal transition, locked incident, postmortem before resolution).

**Rules:** no logic, no imports from other app modules.

**Tests first:** each is an `Exception` subclass; `ValidationError` keeps `field`.
