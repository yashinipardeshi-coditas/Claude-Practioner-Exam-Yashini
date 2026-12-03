def _add(client, iid, **over):
    data = {"description": "Fix pool", "owner": "Ben", "due": "", "actor": "alice", **over}
    return client.post(f"/incidents/{iid}/actions", data=data)


def test_add_then_toggle_shows_done(client, web_incident):
    assert _add(client, web_incident, due="2026-02-01").status_code == 303
    page = client.get(f"/incidents/{web_incident}").text
    assert "Fix pool" in page and "2026-02-01" in page
    r = client.post("/actions/1/toggle", data={"actor": "alice"})
    assert r.status_code == 303 and r.headers["location"] == f"/incidents/{web_incident}"


def test_validation(client, web_incident):
    assert _add(client, web_incident, due="not-a-date").status_code == 400
    assert _add(client, web_incident, description="").status_code == 400
    assert _add(client, web_incident, owner="").status_code == 400


def test_works_on_resolved(client, web_resolved):
    assert _add(client, web_resolved).status_code == 303
    assert client.post("/actions/1/toggle", data={"actor": "a"}).status_code == 303


def test_unknown_action_404(client):
    assert client.post("/actions/999/toggle", data={"actor": "a"}).status_code == 404


def test_counts_on_detail(client, web_incident):
    _add(client, web_incident)
    _add(client, web_incident, description="Second")
    client.post("/actions/1/toggle", data={"actor": "a"})
    page = client.get(f"/incidents/{web_incident}").text.lower()
    assert "open" in page and "done" in page
