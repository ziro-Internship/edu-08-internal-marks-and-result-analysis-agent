from app.tools.marks_tools import (
    compute_grades,
    flag_at_risk,
    ingest_marks_sheets,
    lookup_student_record,
    send_message,
)

NEEDS_APPROVAL: set[str] = {"send_message"}

TOOLS = [
    send_message,
    ingest_marks_sheets,
    compute_grades,
    flag_at_risk,
    lookup_student_record,
]

__all__ = [
    "NEEDS_APPROVAL",
    "TOOLS",
    "send_message",
    "ingest_marks_sheets",
    "compute_grades",
    "flag_at_risk",
    "lookup_student_record",
]
