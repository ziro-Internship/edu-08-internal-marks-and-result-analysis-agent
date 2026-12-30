from pathlib import Path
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


def validate_user_input(message: str) -> tuple[bool, str]:
    """Guardrail for empty or overly long user prompts."""
    cleaned = message.strip()
    if not cleaned:
        return False, "Input cannot be empty."
    if len(cleaned) > 4000:
        return False, "Input exceeds maximum allowed length (4000 chars)."
    return True, ""


def validate_send_args(args: dict[str, Any]) -> tuple[bool, str]:
    """Guardrail for outbound message arguments before approval/execution."""
    recipient = str(args.get("to", args.get("recipient", ""))).strip()
    text = str(args.get("text", args.get("message", ""))).strip()
    if not recipient:
        return False, "Missing recipient for send_message."
    if not text:
        return False, "Message body cannot be empty."
    if len(text) > 2000:
        return False, "Message body exceeds 2000-character guardrail."
    return True, ""


def retrieve_project_docs(query: str, max_snippets: int = 3) -> list[dict[str, str]]:
    """Retrieve relevant snippets from local project markdown docs (RAG)."""
    doc_paths = [
        Path("DATA_SCHEMA.md"),
        Path("data/DATA_CARD.md"),
        Path("DESIGN.md"),
        Path("PROBLEM.md"),
    ]
    terms = [t.lower() for t in query.split() if len(t) > 2]
    matches: list[dict[str, str]] = []

    for path in doc_paths:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        best_score = 0
        best_para = ""
        for para in paragraphs:
            low = para.lower()
            score = sum(1 for term in terms if term in low)
            if score > best_score:
                best_score = score
                best_para = para
        if best_score > 0:
            matches.append(
                {
                    "source": str(path),
                    "snippet": best_para[:400],
                    "score": str(best_score),
                }
            )

    matches.sort(key=lambda item: int(item["score"]), reverse=True)
    return matches[:max_snippets]


def get_thread_memory_summary(graph: Any, thread_id: str) -> dict[str, Any]:
    """Inspect persisted checkpointer state for a thread (conversation memory)."""
    config = {"configurable": {"thread_id": thread_id}}
    state_snapshot = graph.get_state(config) if hasattr(graph, "get_state") else None
    values = getattr(state_snapshot, "values", {}) or {}
    messages = values.get("messages", [])
    return {
        "thread_id": thread_id,
        "message_count": len(messages),
        "pending_action": values.get("pending_action"),
        "subject_code": values.get("subject_code"),
    }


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


def _invoke_tool(tool_name: str, tool_args: dict[str, Any]) -> str:
    """Invoke a LangChain tool or callable safely."""
    tool_obj = _TOOLS_BY_NAME.get(tool_name)
    if tool_obj is None:
        return f"Error: {tool_name} is not a valid tool."
    if hasattr(tool_obj, "invoke"):
        return str(tool_obj.invoke(tool_args))
    return str(tool_obj(**tool_args))


def _agent_node(state: AgentState, llm: Any = None) -> dict[str, Any]:
    messages = state.get("messages", [])
    pending = state.get("pending_action")

    # Resume path: leave execution/cancellation to _route_after_agent -> _execute_approved_node
    if pending and state.get("approved") is not None:
        return {}

    last_human = next(
        (m for m in reversed(messages) if isinstance(m, HumanMessage)),
        None,
    )

    if not pending and last_human is not None:
        raw_text = str(last_human.content)
        ok, reason = validate_user_input(raw_text)
        if not ok:
            return {
                "messages": [AIMessage(content=f"Blocked by guardrail: {reason}")],
                "pending_action": None,
                "approved": None,
            }

        parsed = _extract_send_request(raw_text)
        if parsed is not None:
            recipient, text = parsed
            args = {"to": recipient, "text": text}
            valid_args, arg_reason = validate_send_args(args)
            if not valid_args:
                return {
                    "messages": [AIMessage(content=f"Blocked by guardrail: {arg_reason}")],
                    "pending_action": None,
                    "approved": None,
                }
            pending_action = {
                "id": "call_send_message_1",
                "name": "send_message",
                "args": args,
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

    if llm is not None:
        bound_llm = llm.bind_tools(TOOLS) if hasattr(llm, "bind_tools") else llm
        prompt_messages = [SystemMessage(content=SYSTEM_PROMPT), *messages]
        response = bound_llm.invoke(prompt_messages)
        tool_calls = getattr(response, "tool_calls", None) or []
        if tool_calls:
            first_call = tool_calls[0]
            call_name = first_call.get("name", "")
            call_args = first_call.get("args", {})
            if requires_approval(call_name):
                if call_name == "send_message":
                    ok, reason = validate_send_args(call_args)
                    if not ok:
                        return {
                            "messages": [AIMessage(content=f"Blocked by guardrail: {reason}")],
                            "pending_action": None,
                            "approved": None,
                        }
                return {
                    "messages": [response],
                    "pending_action": {
                        "id": first_call.get("id", "call_1"),
                        "name": call_name,
                        "args": call_args,
                    },
                    "approved": None,
                }
        return {"messages": [response], "pending_action": None}

    if last_human is not None:
        text = str(last_human.content).strip()
        lower = text.lower()
        if any(k in lower for k in ("city", "lookup", "look up", "record", "find ")):
            query = (
                lower.replace("lookup", "")
                .replace("look up", "")
                .replace("city", "")
                .strip(" :?")
                or text
            )
            tool_result = _invoke_tool("lookup_record", {"query": query})
            call_id = "call_lookup_record_1"
            ai_call = AIMessage(
                content="",
                tool_calls=[
                    {
                        "id": call_id,
                        "name": "lookup_record",
                        "args": {"query": query},
                        "type": "tool_call",
                    }
                ],
            )
            tool_msg = ToolMessage(content=tool_result, tool_call_id=call_id, name="lookup_record")
            final_msg = AIMessage(content=f"Result: {tool_result}.")
            return {
                "messages": [ai_call, tool_msg, final_msg],
                "pending_action": None,
            }

        if any(k in lower for k in ("schema", "table", "dataset", "faker", "design", "policy", "doc")):
            docs = retrieve_project_docs(text)
            if docs:
                context_block = "\n".join(
                    f"[{d['source']}] {d['snippet']}" for d in docs
                )
                return {
                    "messages": [
                        AIMessage(content=f"Relevant docs found:\n{context_block}")
                    ],
                    "pending_action": None,
                }

        return {
            "messages": [
                AIMessage(
                    content="I can help analyze marks sheets or look up records and cities for you."
                )
            ],
            "pending_action": None,
        }

    return {"messages": [AIMessage(content="Ready to analyze marks sheets.")], "pending_action": None}


def _execute_approved_node(state: AgentState) -> dict[str, Any]:
    pending = state.get("pending_action")
    if not pending:
        return {"pending_action": None, "approved": None}

    if state.get("approved") is False:
        return {
            "messages": [AIMessage(content="Action cancelled by reviewer.")],
            "pending_action": None,
            "approved": None,
        }

    tool_name = pending["name"]
    tool_args = pending.get("args", {})
    call_id = pending.get("id", "call_approved")

    if tool_name == "send_message":
        ok, reason = validate_send_args(tool_args)
        if not ok:
            return {
                "messages": [AIMessage(content=f"Blocked by guardrail: {reason}")],
                "pending_action": None,
                "approved": None,
            }

    result_text = _invoke_tool(tool_name, tool_args)
    return {
        "messages": [
            ToolMessage(content=result_text, tool_call_id=call_id),
            AIMessage(content=result_text),
        ],
        "pending_action": None,
        "approved": None,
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
        content = _invoke_tool(name, call.get("args", {}))
        outputs.append(ToolMessage(content=content, tool_call_id=call.get("id", "call_tool")))
    return {"messages": outputs}


def _route_after_agent(state: AgentState) -> str:
    pending = state.get("pending_action")
    if pending and state.get("approved") is not None:
        return "execute_approved"
    if pending:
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
    builder.add_node("execute_approved", _execute_approved_node)
    builder.add_node("tools", _tools_node)

    builder.add_edge(START, "agent")
    builder.add_conditional_edges(
        "agent",
        _route_after_agent,
        {
            "execute_approved": "execute_approved",
            "tools": "tools",
            END: END,
        },
    )
    builder.add_edge("execute_approved", END)
    builder.add_edge("tools", "agent")

    return builder.compile(checkpointer=checkpointer or MemorySaver())


def run(graph: Any, thread_id: str, message: str) -> dict[str, Any]:
    """Invoke the compiled graph for a given thread and user message after input checks."""
    ok, reason = validate_user_input(message)
    if not ok:
        return {
            "messages": [HumanMessage(content=message), AIMessage(content=f"Blocked by guardrail: {reason}")],
            "pending_action": None,
        }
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
    "retrieve_project_docs",
    "get_thread_memory_summary",
    "validate_user_input",
    "validate_send_args",
]
