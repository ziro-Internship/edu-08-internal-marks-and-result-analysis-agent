from typing import Any

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from app.graph import build_graph, run

app = FastAPI(title="Internal Marks & Result Analysis Agent")

_GRAPH = build_graph()
_THREADS: dict[str, dict[str, Any]] = {}


class ChatRequest(BaseModel):
    thread_id: str
    message: str


class ApproveRequest(BaseModel):
    thread_id: str
    approve: bool


class ChannelWebhookPayload(BaseModel):
    channel: str = "web"
    sender_id: str
    text: str


def _latest_ai_reply(state: dict[str, Any]) -> str:
    messages = state.get("messages", [])
    ai_messages = [
        m
        for m in messages
        if getattr(m, "type", None) == "ai" or m.__class__.__name__ == "AIMessage"
    ]
    if not ai_messages:
        return ""
    return str(ai_messages[-1].content)


@app.get("/health")
def health() -> dict[str, bool]:
    """Service health check expected by tests/test_api.py."""
    return {"ok": True}


@app.post("/chat")
def chat(req: ChatRequest) -> dict[str, Any]:
    out = run(_GRAPH, req.thread_id, req.message)
    _THREADS[req.thread_id] = out
    return {
        "thread_id": req.thread_id,
        "reply": _latest_ai_reply(out),
        "pending_action": out.get("pending_action"),
    }


@app.post("/approve")
def approve(req: ApproveRequest) -> dict[str, Any]:
    config = {"configurable": {"thread_id": req.thread_id}}
    _GRAPH.update_state(config, {"approved": req.approve}, as_node="agent")
    out = _GRAPH.invoke(None, config)
    _THREADS[req.thread_id] = out
    return {
        "thread_id": req.thread_id,
        "reply": _latest_ai_reply(out),
        "pending_action": out.get("pending_action"),
    }


@app.get("/channel/health")
def channel_health() -> dict[str, str]:
    """Health check for connected web chat / messaging channel."""
    return {"status": "ok", "channel": "web"}


@app.post("/channel/webhook")
def channel_webhook(payload: ChannelWebhookPayload) -> dict[str, Any]:
    """Normalized channel adapter for web chat, Telegram, or WhatsApp test webhooks."""
    thread_id = f"{payload.channel}:{payload.sender_id}"
    result = chat(ChatRequest(thread_id=thread_id, message=payload.text))
    return {
        "channel": payload.channel,
        **result,
    }


@app.get("/channel", response_class=HTMLResponse)
def channel_ui() -> str:
    """Minimal browser web-chat UI for testing the HoD agent channel."""
    return """<!doctype html>
<html>
  <head><meta charset="utf-8"><title>HoD Marks Agent Channel</title></head>
  <body>
    <h3>Internal Marks &amp; Result Analysis Agent (Web Channel)</h3>
    <div id="log" style="white-space:pre-wrap;border:1px solid #ccc;padding:12px;height:260px;overflow:auto;"></div>
    <input id="msg" placeholder="Type a message or 'send Asha: meeting at 5'" style="width:70%;" />
    <button onclick="sendMsg()">Send</button>
    <button onclick="decide(true)">Approve</button>
    <button onclick="decide(false)">Reject</button>
    <script>
      const threadId = "web-hod-1";
      const log = document.getElementById("log");
      async function sendMsg() {
        const input = document.getElementById("msg");
        const text = input.value.trim();
        if (!text) return;
        log.textContent += "\\nYou: " + text;
        input.value = "";
        const res = await fetch("/chat", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({thread_id: threadId, message: text})
        });
        const data = await res.json();
        log.textContent += "\\nAgent: " + (data.reply || JSON.stringify(data));
      }
      async function decide(approve) {
        const res = await fetch("/approve", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({thread_id: threadId, approve})
        });
        const data = await res.json();
        log.textContent += "\\nApproval: " + (data.reply || JSON.stringify(data));
      }
    </script>
  </body>
</html>"""
