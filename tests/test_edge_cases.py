from fastapi.testclient import TestClient

from app.api import app
from app.graph import build_graph, run, validate_send_args, validate_user_input

client = TestClient(app)


def test_empty_and_oversized_inputs_are_blocked():
    ok_empty, _ = validate_user_input("   \n\t  ")
    assert not ok_empty

    ok_long, _ = validate_user_input("x" * 4001)
    assert not ok_long

    graph = build_graph()
    out = run(graph, "edge_empty_1", "   ")
    assert "Blocked by guardrail" in out["messages"][-1].content
    assert out["pending_action"] is None


def test_malformed_send_args_rejected():
    assert validate_send_args({"to": "", "text": "hello"})[0] is False
    assert validate_send_args({"to": "HoD", "text": "   "})[0] is False
    assert validate_send_args({"to": "HoD", "text": "a" * 2001})[0] is False


def test_approval_rejection_clears_pending_action():
    thread_id = "edge-reject-1"
    chat_resp = client.post(
        "/chat",
        json={"thread_id": thread_id, "message": "send Asha: please review marks"},
    )
    assert chat_resp.status_code == 200
    assert chat_resp.json()["pending_action"] is not None

    reject_resp = client.post(
        "/approve",
        json={"thread_id": thread_id, "approve": False},
    )
    assert reject_resp.status_code == 200
    body = reject_resp.json()
    assert body["pending_action"] is None
    assert "cancelled" in body["reply"].lower()


def test_webhook_rejects_missing_sender_id():
    resp = client.post(
        "/channel/webhook",
        json={"channel": "web", "text": "hello"},
    )
    assert resp.status_code == 422
