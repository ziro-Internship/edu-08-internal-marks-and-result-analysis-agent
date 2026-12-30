from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    """LangGraph state schema for the Internal Marks & Result Analysis Agent."""

    messages: Annotated[list[Any], add_messages]
    approved: bool | None
    pending_action: dict[str, Any] | None
    subject_code: str | None
    at_risk_flags: list[dict[str, Any]]
