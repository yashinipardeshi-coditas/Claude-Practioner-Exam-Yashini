# Spec: routers/metrics.py

**Route:** `GET /metrics` renders `metrics.html` from `metrics.compute_metrics` using current UTC time.

**Tests first:** empty DB renders with zeros and "n/a" for MTTA/MTTR; seeded data shows expected numbers.
