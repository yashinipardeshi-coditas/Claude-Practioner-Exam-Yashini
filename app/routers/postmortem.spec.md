# Spec: routers/postmortem.py

**Routes:** `GET /incidents/{id}/postmortem` (form prefilled if saved; 409 page if unresolved), `POST /incidents/{id}/postmortem` form: summary, root_cause, impact, lessons, actor -> 303 to detail.

**Tests first:** GET/POST 409 on open incident; save on resolved then visible on detail.
