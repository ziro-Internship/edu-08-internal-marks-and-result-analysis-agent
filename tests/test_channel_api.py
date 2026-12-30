from fastapi.testclient import TestClient

from app.api import app

client = TestClient(app)


def test_channel_health_and_webhook():
    health = client.get("/channel/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    resp = client.post(
        "/channel/webhook",
        json={"channel": "web", "sender_id": "hod_1", "text": "hello"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["thread_id"] == "web:hod_1"
    assert "reply" in body


def test_channel_ui_serves_html():
    resp = client.get("/channel")
    assert resp.status_code == 200
    assert "HoD Marks Agent Channel" in resp.text
