def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


def test_app_starts_on_empty_db_and_serves_index(client):
    assert client.get("/").status_code == 200


def test_unknown_incident_404(client):
    assert client.get("/incidents/999").status_code == 404


def test_schema_created_on_startup(tmp_path):
    import sqlite3
    from fastapi.testclient import TestClient
    from app.main import create_app
    path = tmp_path / "fresh.db"
    with TestClient(create_app(str(path))):
        pass
    names = {r[0] for r in sqlite3.connect(path).execute(
        "SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"incidents", "services", "timeline_entries"} <= names
