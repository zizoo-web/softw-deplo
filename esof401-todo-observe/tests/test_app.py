from app.main import create_app


def client():
    return create_app().test_client()


def test_health():
    r = client().get("/health")
    assert r.status_code == 200 and r.get_json()["status"] == "ok"


def test_create_and_get_todo():
    c = client()
    r = c.post("/todos", json={"title": "write report"})
    assert r.status_code == 201
    assert c.get(f"/todos/{r.get_json()['id']}").get_json()["title"] == "write report"


def test_validation_and_404():
    c = client()
    assert c.post("/todos", json={}).status_code == 400
    assert c.get("/todos/999").status_code == 404


def test_metrics_exposed():
    c = client()
    c.get("/health")
    body = c.get("/metrics").data.decode()
    assert "http_requests_total" in body
