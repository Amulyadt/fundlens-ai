from fastapi.testclient import TestClient

from app.main import app


def test_health_and_frontend():
    with TestClient(app) as c:
        h = c.get("/api/health").json()
        assert h["status"] == "ok" and h["holdings_rows"] == 13969 and h["memory_backend"] == "sqlite"
        assert c.get("/").status_code == 200 and "FundLens" in c.get("/").text
        assert c.get("/api/preferences/user-test1").json()["preferences"] == {}
        assert c.post("/api/chat", json={"message": "hi", "thread_id": "bad id!"}).status_code == 400
