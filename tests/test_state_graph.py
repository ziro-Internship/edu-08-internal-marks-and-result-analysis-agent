from app.graph import build_system_message, get_pending_action, requires_approval
from app.state import AgentState


def test_state_helpers_and_approval_routing():
    state: AgentState = {
        "messages": [],
        "approved": None,
        "pending_action": {"name": "send_message", "args": {"to": "Asha", "text": "hi"}},
        "subject_code": "CS401",
        "at_risk_flags": [],
    }
    assert get_pending_action(state)["name"] == "send_message"
    assert requires_approval("send_message") is True
    assert requires_approval("compute_grades") is False
    assert "Internal Marks" in build_system_message()["content"]
