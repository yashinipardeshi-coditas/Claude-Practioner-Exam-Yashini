PM = {"summary": "s", "root_cause": "rc", "impact": "i", "lessons": "l", "actor": "alice"}


def test_get_and_post_409_when_unresolved(client, web_incident):
    assert client.get(f"/incidents/{web_incident}/postmortem").status_code == 409
    assert client.post(f"/incidents/{web_incident}/postmortem", data=PM).status_code == 409


def test_save_then_visible_on_detail(client, web_resolved):
    assert client.get(f"/incidents/{web_resolved}/postmortem").status_code == 200
    r = client.post(f"/incidents/{web_resolved}/postmortem",
                    data={**PM, "root_cause": "bad config push"})
    assert r.status_code == 303
    assert "bad config push" in client.get(f"/incidents/{web_resolved}").text


def test_form_prefilled_after_save(client, web_resolved):
    client.post(f"/incidents/{web_resolved}/postmortem", data={**PM, "summary": "unique-sum"})
    assert "unique-sum" in client.get(f"/incidents/{web_resolved}/postmortem").text


def test_empty_field_400(client, web_resolved):
    assert client.post(f"/incidents/{web_resolved}/postmortem",
                       data={**PM, "impact": ""}).status_code == 400


def test_missing_incident_404(client):
    assert client.get("/incidents/999/postmortem").status_code == 404
