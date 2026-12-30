from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from app.prompts import SYSTEM_PROMPT
from app.state import AgentState
from app.tools import NEEDS_APPROVAL, TOOLS

_TOOLS_BY_NAME = {
    getattr(t, "name", getattr(t, "__name__", "")): t for t in TOOLS
}


def get_pending_action(state: AgentState) -> dict[str, Any] | None:
    """Return the current pending human-in-the-loop action, if any."""
    return state.get("pending_action")


def requires_approval(tool_name: str) -> bool:
    """Check whether a tool call requires HoD approval before execution."""
    return tool_name in NEEDS_APPROVAL


def build_system_message() -> dict[str, str]:
    """Build the system instruction message for agent nodes."""
    return {"role": "system", "content": SYSTEM_PROMPT}


def _extract_send_request(text: str) -> tuple[str, str] | None:
    """Parse 'send <recipient>: <message>' for offline/demo approval flows."""
    lower = text.strip()
    if not lower.lower().startswith("send ") or ":" not in lower:
        return None
    target_part, msg_part = lower[5:].split(":", 1)
    recipient = target_part.strip()
    message = msg_part.strip()
    if not recipient or not message:
        return None
    return recipient, message


def _agent_node(state: AgentState, llm: Any = None) -> dict[str, Any]:
    messages = state.get("messages", [])
    pending = state.get("pending_action")
    approved = state.get("approved")

    # 1. Resume path: if there is a pending action and explicit approval decision,
    #    handle it BEFORE inspecting last_human (which is still the original prompt).
    if pending and approved is True:
        tool_name = pending["name"]
        tool_args = pending.get("args", {})
        call_id = pending.get("id", "call_approved")
        tool_obj = _TOOLS_BY_NAME.get(tool_name)

        if tool_obj is None:
            result_text = f"Error: {tool_name} is not a valid tool."
        elif hasattr(tool_obj, "invoke"):
            result_text = str(tool_obj.invoke(tool_args))
        else:
            result_text = str(tool_obj(**tool_args))

        tool_msg = ToolMessage(content=result_text, tool_call_id=call_id)
        final_msg = AIMessage(content=result_text)
        return {
            "messages": [tool_msg, final_msg],
            "pending_action": None,
            "approved": None,
        }

    if pending and approved is False:
        msg = AIMessage(content="Action cancelled by reviewer.")
        return {
            "messages": [msg],
            "pending_action": None,
            "approved": None,
        }

    # 2. Only check for a new "send <to>: <text>" request when NOT already pending
    if not pending:
        last_human = next(
            (m for m in reversed(messages) if isinstance(m, HumanMessage)),
            None,
        )
        if last_human is not None:
            parsed = _extract_send_request(str(last_human.content))
            if parsed is not None:
                recipient, text = parsed
                pending_action = {
                    "id": "call_send_message_1",
                    "name": "send_message",
                    "args": {"to": recipient, "text": text},
                }
                ai_msg = AIMessage(
                    content=f"Approval required to send message to {recipient}.",
                    tool_calls=[
                        {
                            "id": pending_action["id"],
                            "name": "send_message",
                            "args": pending_action["args"],
                            "type": "tool_call",
                        }
                    ],
                )
                return {
                    "messages": [ai_msg],
                    "pending_action": pending_action,
                    "approved": None,
                }

    # 3. Delegate to provided LLM if available
    if llm is not None:
        bound_llm = llm.bind_tools(TOOLS) if hasattr(llm, "bind_tools") else llm
        prompt_messages = [SystemMessage(content=SYSTEM_PROMPT), *messages]
        response = bound_llm.invoke(prompt_messages)
        tool_calls = getattr(response, "tool_calls", None) or []
        if tool_calls:
            first_call = tool_calls[0]
            call_name = first_call.get("name", "")
            if requires_approval(call_name):
                return {
                    "messages": [response],
                    "pending_action": {
                        "id": first_call.get("id", "call_1"),
                        "name": call_name,
                        "args": first_call.get("args", {}),
                    },
                    "approved": None,
                }
        return {"messages": [response], "pending_action": None}

    return {
        "messages": [AIMessage(content="Ready to analyze marks sheets.")],
        "pending_action": None,
    }


def _tools_node(state: AgentState) -> dict[str, Any]:
    messages = state.get("messages", [])
    if not messages:
        return {}
    last_msg = messages[-1]
    tool_calls = getattr(last_msg, "tool_calls", None) or []
    outputs: list[ToolMessage] = []
    for call in tool_calls:
        name = call.get("name", "")
        if requires_approval(name):
            continue
        tool_obj = _TOOLS_BY_NAME.get(name)
        args = call.get("args", {})
        if tool_obj is None:
            content = f"Error: {name} is not a valid tool."
        elif hasattr(tool_obj, "invoke"):
            content = str(tool_obj.invoke(args))
        else:
            content = str(tool_obj(**args))
        outputs.append(ToolMessage(content=content, tool_call_id=call.get("id", "call_tool")))
    return {"messages": outputs}


def _route_after_agent(state: AgentState) -> str:
    if state.get("pending_action"):
        return END
    messages = state.get("messages", [])
    if messages:
        last_msg = messages[-1]
        tool_calls = getattr(last_msg, "tool_calls", None) or []
        if tool_calls and not requires_approval(tool_calls[0].get("name", "")):
            return "tools"
    return END


def build_graph(llm: Any = None, checkpointer: Any = None):
    """Build and compile the LangGraph agent with human-in-the-loop approval support."""
    builder = StateGraph(AgentState)
    builder.add_node("agent", lambda state: _agent_node(state, llm=llm))
    builder.add_node("tools", _tools_node)

    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", _route_after_agent, {"tools": "tools", END: END})
    builder.add_edge("tools", "agent")

    return builder.compile(checkpointer=checkpointer or MemorySaver())


def run(graph: Any, thread_id: str, message: str) -> dict[str, Any]:
    """Invoke the compiled graph for a given thread and user message."""
    config = {"configurable": {"thread_id": thread_id}}
    return graph.invoke({"messages": [HumanMessage(content=message)]}, config)


__all__ = [
    "AgentState",
    "TOOLS",
    "NEEDS_APPROVAL",
    "build_graph",
    "run",
    "build_system_message",
    "get_pending_action",
    "requires_approval",
]
