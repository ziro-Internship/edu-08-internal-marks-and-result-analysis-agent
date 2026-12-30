from typing import Any

from app.prompts import SYSTEM_PROMPT
from app.state import AgentState
from app.tools import NEEDS_APPROVAL, TOOLS


def get_pending_action(state: AgentState) -> dict[str, Any] | None:
    """Return the current pending human-in-the-loop action, if any."""
    return state.get("pending_action")


def requires_approval(tool_name: str) -> bool:
    """Check whether a tool call requires HoD approval before execution."""
    return tool_name in NEEDS_APPROVAL


def build_system_message() -> dict[str, str]:
    """Build the system instruction message for agent nodes."""
    return {"role": "system", "content": SYSTEM_PROMPT}


__all__ = [
    "AgentState",
    "TOOLS",
    "NEEDS_APPROVAL",
    "build_system_message",
    "get_pending_action",
    "requires_approval",
]
