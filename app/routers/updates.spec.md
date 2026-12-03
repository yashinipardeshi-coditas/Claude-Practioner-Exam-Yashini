# Spec: routers/updates.py

**Route:** `POST /incidents/{id}/updates` form: author, message -> 303 to detail.

**Tests first:** update appears on timeline; blank message 400; resolved 409.
