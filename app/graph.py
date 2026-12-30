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
