"""Shared fixtures. Each test gets its own temp SQLite file and a fixed clock."""
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import create_app
from app.services import catalog, incidents

T0 = datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc)


def at(minutes=0, seconds=0):
    """A time offset from T0."""
    return T0 + timedelta(minutes=minutes, seconds=seconds)


@pytest.fixture
def conn(tmp_path):
    c = db.get_conn(str(tmp_path / "test.db"))
    db.init_db(c)
    yield c
    c.close()


@pytest.fixture
def service_id(conn):
    return catalog.create_service(conn, "checkout-api")


@pytest.fixture
def make_incident(conn, service_id):
    def _make(severity="SEV1", title="Checkout 500s", now=T0):
        return incidents.create_incident(
            conn, title, "details", severity, service_id, "alice", now
        )
    return _make


@pytest.fixture
def incident_id(make_incident):
    return make_incident()


@pytest.fixture
def resolved_incident_id(conn, incident_id):
    for i, status in enumerate(("identified", "resolved"), start=1):
        incidents.change_status(conn, incident_id, status, "alice", at(i))
    return incident_id


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(str(tmp_path / "web.db")), follow_redirects=False) as c:
        yield c


# ---- HTTP helpers --------------------------------------------------------

@pytest.fixture
def web_service(client):
    client.post("/services", data={"name": "checkout-api"})
    return 1


@pytest.fixture
def web_incident(client, web_service):
    """Create an incident through the UI; return its id."""
    r = client.post("/incidents", data={
        "title": "Checkout 500s", "description": "d", "severity": "SEV1",
        "service_id": web_service, "actor": "alice"})
    assert r.status_code == 303
    return int(r.headers["location"].rstrip("/").split("/")[-1])


@pytest.fixture
def web_resolved(client, web_incident):
    for s in ("identified", "resolved"):
        assert client.post(f"/incidents/{web_incident}/status",
                           data={"status": s, "actor": "alice"}).status_code == 303
    return web_incident
