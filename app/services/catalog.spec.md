# Spec: services/catalog.py (Service entity)

**Purpose:** manage affected services.

**Interface**
- `create_service(conn, name) -> int` : name required, <=80 chars, unique case-insensitive; else `ValidationError`.
- `list_services(conn) -> list[Row]` sorted by name.
- `get_service(conn, service_id) -> Row` or `NotFoundError`.

**Tests first:** create/list; duplicate (different case) rejected; blank rejected.
