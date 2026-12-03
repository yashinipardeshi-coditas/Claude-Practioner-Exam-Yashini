def test_empty_db_zeros_and_na(client):
    r = client.get("/metrics")
    assert r.status_code == 200
    assert "n/a" in r.text.lower()


def test_seeded_data_shown(client, web_incident):
    client.post(f"/incidents/{web_incident}/actions",
                data={"description": "d", "owner": "o", "due": "", "actor": "a"})
    client.post(f"/incidents/{web_incident}/updates", data={"author": "a", "message": "m"})
    r = client.get("/metrics")
    assert r.status_code == 200 and "SEV1" in r.text
