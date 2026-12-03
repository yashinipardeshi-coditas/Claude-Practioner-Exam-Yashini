def _add(client, iid, name, role):
    return client.post(f"/incidents/{iid}/participants",
                       data={"name": name, "role": role, "actor": "alice"})


def test_add_responder(client, web_incident):
    assert _add(client, web_incident, "Ben", "responder").status_code == 303
    assert "Ben" in client.get(f"/incidents/{web_incident}").text


def test_second_ic_leaves_one_ic(client, web_incident):
    _add(client, web_incident, "Asha", "IC")
    _add(client, web_incident, "Zed", "IC")
    page = client.get(f"/incidents/{web_incident}").text
    assert "Asha" in page and "Zed" in page
    assert page.count(">IC<") == 1 or page.count("IC</") == 1


def test_validation(client, web_incident):
    assert _add(client, web_incident, "", "ops").status_code == 400
    assert _add(client, web_incident, "Ben", "boss").status_code == 400


def test_resolved_409(client, web_resolved):
    assert _add(client, web_resolved, "Ben", "ops").status_code == 409


def test_missing_incident_404(client):
    assert _add(client, 999, "Ben", "ops").status_code == 404
