"""Day 14: run scripted conversations from evals/conversations.yaml and write evals/report.md.

Run:
    python evals/run_evals.py
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Any

import yaml
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import MemorySaver

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.graph import build_graph  # noqa: E402


def _extract_tool_names(messages: list[Any]) -> list[str]:
    names: list[str] = []
    for msg in messages:
        if isinstance(msg, AIMessage):
            for call in getattr(msg, "tool_calls", None) or []:
                name = call.get("name") if isinstance(call, dict) else getattr(call, "name", None)
                if name:
                    names.append(str(name))
        elif isinstance(msg, ToolMessage):
            name = getattr(msg, "name", None)
            if name:
                names.append(str(name))
    return names


def _latest_reply_text(messages: list[Any]) -> str:
    for msg in reversed(messages):
        if isinstance(msg, AIMessage):
            content = getattr(msg, "content", "")
            if isinstance(content, list):
                return " ".join(
                    part.get("text", "") if isinstance(part, dict) else str(part)
                    for part in content
                )
            return str(content)
    if messages:
        return str(getattr(messages[-1], "content", ""))
    return ""


def check_case(case: dict[str, Any], out: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    messages = out.get("messages") or []
    reply = _latest_reply_text(messages).lower()
    tools = _extract_tool_names(messages)
    pending = out.get("pending_action") or {}
    pending_name = pending.get("name") if isinstance(pending, dict) else None

    for word in case.get("expect_text", []) or []:
        needle = str(word).lower()
        if needle not in reply:
            problems.append(f"reply missing '{word}'")

    expect_tool = case.get("expect_tool")
    if expect_tool and expect_tool not in tools:
        problems.append(f"tool '{expect_tool}' not called (saw {tools})")

    expect_pending = case.get("expect_pending")
    if expect_pending and pending_name != expect_pending:
        problems.append(f"expected pending '{expect_pending}', got '{pending_name}'")

    if case.get("expect_blocked") is True:
        if "blocked" not in reply and "cancelled" not in reply:
            problems.append("expected guardrail/block message in reply")

    return problems


def run_evals(yaml_path: Path, report_path: Path, max_cases: int | None = None) -> tuple[int, int, str]:
    raw = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    cases = raw.get("cases", raw) if isinstance(raw, dict) else raw
    if not isinstance(cases, list):
        raise ValueError(f"Expected list of cases in {yaml_path}")
    if max_cases is not None:
        cases = cases[:max_cases]

    graph = build_graph(checkpointer=MemorySaver())
    rows: list[str] = []
    passed = 0
    total_ms = 0.0

    for idx, case in enumerate(cases, start=1):
        case_id = str(case.get("id", f"case-{idx}"))
        prompt = str(case.get("say", ""))
        thread_id = f"eval-{idx}-{case_id}"
        config = {"configurable": {"thread_id": thread_id}}

        t0 = time.perf_counter()
        try:
            out = graph.invoke({"messages": [HumanMessage(content=prompt)]}, config)
            problems = check_case(case, out)
        except Exception as exc:  # noqa: BLE001
            problems = [f"exception: {type(exc).__name__}: {exc}"]
        elapsed_ms = (time.perf_counter() - t0) * 1000
        total_ms += elapsed_ms

        ok = not problems
        if ok:
            passed += 1
        status = "PASS" if ok else "FAIL"
        notes = "; ".join(problems) if problems else "ok"
        rows.append(f"| {case_id} | {status} | {elapsed_ms:.0f} ms | {notes} |")

    total = len(cases)
    rate = round(100.0 * passed / max(total, 1), 1)
    avg_ms = round(total_ms / max(total, 1), 1)

    report = "\n".join(
        [
            "# Eval report",
            "",
            f"- **Pass rate:** {rate}% ({passed}/{total})",
            f"- **Avg latency:** {avg_ms} ms",
            "",
            "| Case | Result | Latency | Notes |",
            "| --- | --- | --- | --- |",
            *rows,
            "",
        ]
    )
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    return passed, total, report


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Day 14 scripted agent evaluations.")
    parser.add_argument(
        "--cases",
        type=Path,
        default=ROOT / "evals" / "conversations.yaml",
        help="Path to conversations YAML file.",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "evals" / "report.md",
        help="Output path for Markdown report.",
    )
    parser.add_argument(
        "--max-cases",
        type=int,
        default=None,
        help="Optional cap on number of cases to run.",
    )
    args = parser.parse_args()

    passed, total, report = run_evals(args.cases, args.report, args.max_cases)
    print(report)
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
