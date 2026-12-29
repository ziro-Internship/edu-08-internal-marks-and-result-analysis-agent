from typing import Any

from langchain_core.tools import tool


@tool
def draft_at_risk_report(subject_code: str, flags: list[dict[str, Any]]) -> str:
    """Generate a structured markdown summary document of at-risk students for the HoD."""
    if not flags:
        return f"### At-Risk Report ({subject_code.upper()})\nNo students flagged."

    lines = [
        f"### At-Risk Report ({subject_code.upper()})",
        f"Total flagged: {len(flags)}",
        "",
    ]
    for f in flags:
        lines.append(
            f"- **{f['roll_no']}** | {f['risk_level']} | {f['reason']} | Status: {f.get('hod_approval', 'PENDING')}"
        )
    return "\n".join(lines)


@tool
def schedule_remedial_meeting(student_name: str, faculty_name: str, date_time: str) -> str:
    """Schedule a remedial review meeting between a flagged student and their faculty mentor."""
    return (
        f"(demo) scheduled remedial meeting for {student_name} "
        f"with {faculty_name} at {date_time}"
    )


@tool
def send_hod_summary_alert(recipient: str, summary: str) -> str:
    """Send an approved at-risk summary alert to an HoD or faculty mentor."""
    return f"(demo) HOD alert sent to {recipient}: {summary}"
