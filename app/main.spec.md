# Spec: main.py

**Purpose:** create the FastAPI app, init the DB, wire routers, map errors to HTTP responses.

**Interface:** `app` (FastAPI instance); `create_app(db_path=None)` factory used by tests with a temp DB.

**Behavior**
- On startup call `db.init_db`.
- Include all routers in `app/routers/`.
- Exception handlers: ValidationError 400, NotFoundError 404, ConflictError 409; HTML error message shown to user.
- `GET /health` returns `{"status": "ok"}`.

**Tests first:** `/health` returns 200; unknown incident id returns 404; app starts against an empty temp DB.
