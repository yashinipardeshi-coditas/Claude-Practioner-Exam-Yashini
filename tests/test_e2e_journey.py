"""Acceptance: create incident -> saved postmortem entirely through the UI routes."""


def test_full_journey(client):
    assert client.post("/services", data={"name": "checkout-api"}).status_code == 303
    r = client.post("/incidents", data={"title": "Checkout 500s", "description": "d",
                                        "severity": "SEV1", "service_id": 1, "actor": "alice"})
    iid = int(r.headers["location"].split("/")[-1])
    base = f"/incidents/{iid}"
    post = lambda path, **d: client.post(base + path, data=d).status_code
    assert post("/participants", name="Asha", role="IC", actor="a") == 303
    assert post("/participants", name="Ben", role="ops", actor="a") == 303
    assert post("/updates", author="Asha", message="Investigating DB") == 303
    assert post("/status", status="identified", actor="Asha") == 303
    assert post("/status", status="monitoring", actor="Asha") == 303
    assert post("/actions", description="Raise pool", owner="Ben", due="2026-03-01", actor="a") == 303
    assert client.post("/actions/1/toggle", data={"actor": "Ben"}).status_code == 303
    assert post("/postmortem", summary="s", root_cause="r", impact="i", lessons="l") == 409
    assert post("/status", status="resolved", actor="Asha") == 303
    assert post("/postmortem", summary="Sum", root_cause="Pool exhausted",
                impact="30m outage", lessons="Alert earlier") == 303
    page = client.get(base).text
    for text in ("Checkout 500s", "Asha", "Investigating DB", "Raise pool",
                 "Pool exhausted", "resolved"):
        assert text in page
    assert client.get("/metrics").status_code == 200
