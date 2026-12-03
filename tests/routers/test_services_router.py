def test_create_then_listed(client):
    r = client.post("/services", data={"name": "payments"})
    assert r.status_code == 303 and r.headers["location"] == "/services"
    assert "payments" in client.get("/services").text


def test_duplicate_and_blank_rejected(client):
    client.post("/services", data={"name": "payments"})
    assert client.post("/services", data={"name": "PAYMENTS"}).status_code == 400
    assert client.post("/services", data={"name": "  "}).status_code == 400
