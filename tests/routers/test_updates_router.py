def _post(client, iid, author="alice", message="Rolling back"):
    return client.post(f"/incidents/{iid}/updates", data={"author": author, "message": message})


def test_update_appears_on_detail_and_timeline(client, web_incident):
    assert _post(client, web_incident).status_code == 303
    assert "Rolling back" in client.get(f"/incidents/{web_incident}").text


def test_blank_fields_400(client, web_incident):
    assert _post(client, web_incident, message="").status_code == 400
    assert _post(client, web_incident, author=" ").status_code == 400


def test_resolved_409(client, web_resolved):
    assert _post(client, web_resolved).status_code == 409


def test_missing_incident_404(client):
    assert _post(client, 999).status_code == 404
