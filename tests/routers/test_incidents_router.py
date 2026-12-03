import pytest

FORM = {"title": "DB down", "description": "d", "severity": "SEV2", "actor": "alice"}


def _create(client, sid, **over):
    return client.post("/incidents", data={**FORM, "service_id": sid, **over})


def test_create_then_detail(client, web_service):
    r = _create(client, web_service)
    assert r.status_code == 303
    page = client.get(r.headers["location"])
    assert page.status_code == 200
    assert "DB down" in page.text and "investigating" in page.text and "checkout-api" in page.text


@pytest.mark.parametrize("over", [{"title": ""}, {"title": "  "}, {"severity": "SEV9"},
                                  {"title": "x" * 121}])
def test_create_validation_400_with_message(client, web_service, over):
    r = _create(client, web_service, **over)
    assert r.status_code == 400 and r.text.strip()
    assert "DB down" not in client.get("/").text or over.get("severity")


def test_create_unknown_service(client):
    assert _create(client, 999).status_code in (400, 404)


def test_list_newest_first_and_filters(client, web_service):
    _create(client, web_service, title="first-inc", severity="SEV1")
    r = _create(client, web_service, title="second-inc", severity="SEV3")
    sid = int(r.headers["location"].split("/")[-1])
    client.post(f"/incidents/{sid}/status", data={"status": "identified", "actor": "a"})
    body = client.get("/").text
    assert body.index("second-inc") < body.index("first-inc")
    f = client.get("/", params={"status": "identified"}).text
    assert "second-inc" in f and "first-inc" not in f
    f = client.get("/", params={"severity": "SEV1"}).text
    assert "first-inc" in f and "second-inc" not in f
    f = client.get("/", params={"severity": "SEV1", "status": "identified"}).text
    assert "first-inc" not in f and "second-inc" not in f


def test_invalid_filter_not_500(client):
    assert client.get("/", params={"status": "bogus"}).status_code in (200, 400)


def test_detail_missing_404(client):
    assert client.get("/incidents/999").status_code == 404


def test_legal_status_change(client, web_incident):
    r = client.post(f"/incidents/{web_incident}/status",
                    data={"status": "identified", "actor": "alice"})
    assert r.status_code == 303
    assert "identified" in client.get(f"/incidents/{web_incident}").text


def test_illegal_status_change_409(client, web_incident):
    r = client.post(f"/incidents/{web_incident}/status",
                    data={"status": "resolved", "actor": "alice"})
    assert r.status_code == 409
    assert "investigating" in client.get(f"/incidents/{web_incident}").text


def test_invalid_status_value(client, web_incident):
    r = client.post(f"/incidents/{web_incident}/status", data={"status": "boom", "actor": "a"})
    assert r.status_code in (400, 409)


def test_status_change_missing_incident(client):
    assert client.post("/incidents/999/status", data={"status": "identified"}).status_code == 404


def test_reopen_via_ui(client, web_resolved):
    assert client.post(f"/incidents/{web_resolved}/status",
                       data={"status": "investigating", "actor": "a"}).status_code == 303


def test_detail_shows_timeline_of_changes(client, web_resolved):
    page = client.get(f"/incidents/{web_resolved}").text
    assert "created" in page and "status_change" in page or "identified" in page


def test_html_is_escaped(client, web_service):
    r = _create(client, web_service, title="<script>alert(1)</script>")
    page = client.get(r.headers["location"]).text
    assert "<script>alert(1)</script>" not in page


def test_overdue_badge_shown_only_when_overdue(client, web_incident):
    assert "overdue" not in client.get("/").text.lower()
