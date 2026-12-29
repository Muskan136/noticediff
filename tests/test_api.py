import os
os.environ.update(DATABASE_URL="sqlite:///test.db", ADMIN_KEY="k")
from fastapi.testclient import TestClient
from app import main


def test_watch_then_detect_change(monkeypatch):
    pages = iter(["Last date 1 Jan", "Last date 9 Jan"])
    monkeypatch.setattr(main, "check_public", lambda u: None)
    monkeypatch.setattr(main, "fetch", lambda u: next(pages))
    api = TestClient(main.app)
    body = {"name": "n", "url": "https://example.com"}
    assert api.post("/api/watches", json=body).status_code == 401
    h = {"x-admin-key": "k"}
    wid = api.post("/api/watches", json=body, headers=h).json()["id"]
    assert api.post(f"/api/watches/{wid}/check", headers=h).json() == {"changes": 1}
    assert api.get("/api/data").json()["changes"][0]["important"] == 1


def test_check_all_needs_key():
    api = TestClient(main.app)
    assert api.post("/api/check-all").status_code == 401
