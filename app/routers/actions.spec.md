# Spec: routers/actions.py

**Routes**
- `POST /incidents/{id}/actions` form: description, owner, due(optional), actor -> 303 to detail.
- `POST /actions/{id}/toggle` form: actor -> 303 to the owning incident's detail.

**Tests first:** add then toggle shows done; bad due date 400; works on resolved incident; unknown action 404.
