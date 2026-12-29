from app.tools.marks_tools import (
    compute_grades,
    flag_at_risk,
    ingest_marks_sheets,
    lookup_student_record,
)

# Preserve starter exports expected by app/graph.py.
# If your original example_tool.py defines TOOLS or NEEDS_APPROVAL,
# import them from app.tools.example_tool instead of these defaults.
NEEDS_APPROVAL: set[str] = {"send_message"}

TOOLS: list[object] = [
    ingest_marks_sheets,
    compute_grades,
    flag_at_risk,
    lookup_student_record,
]

__all__ = [
    "NEEDS_APPROVAL",
    "TOOLS",
    "ingest_marks_sheets",
    "compute_grades",
    "flag_at_risk",
    "lookup_student_record",
]
