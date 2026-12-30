from app.tools.marks_tools import (
    compute_grades,
    flag_at_risk,
    ingest_marks_sheets,
    lookup_record,
    lookup_student_record,
    send_message,
)
from app.tools.ops_tools import (
    draft_at_risk_report,
    schedule_remedial_meeting,
    send_hod_summary_alert,
)

NEEDS_APPROVAL: set[str] = {
    "send_message",
    "send_hod_summary_alert",
    "schedule_remedial_meeting",
}

TOOLS = [
    send_message,
    lookup_record,
    ingest_marks_sheets,
    compute_grades,
    flag_at_risk,
    lookup_student_record,
    draft_at_risk_report,
    schedule_remedial_meeting,
    send_hod_summary_alert,
]

__all__ = [
    "NEEDS_APPROVAL",
    "TOOLS",
    "send_message",
    "lookup_record",
    "ingest_marks_sheets",
    "compute_grades",
    "flag_at_risk",
    "lookup_student_record",
    "draft_at_risk_report",
    "schedule_remedial_meeting",
    "send_hod_summary_alert",
]
