from typing import Any

from langchain_core.tools import tool

def lookup_student_record(students: list[dict[str, Any]], roll_no: str) -> dict[str, Any] | None:
    """Look up a student roster record by roll number."""
    target = roll_no.strip().upper()
    for student in students:
        if str(student.get("roll_no", "")).strip().upper() == target:
            return student
    return None


def ingest_marks_sheets(batches: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Normalize incoming faculty marks batches into a consistent staging shape."""
    normalized_batches: list[dict[str, Any]] = []
    for batch in batches:
        rows = batch.get("rows", [])
        normalized_rows = []
        for row in rows:
            internal_1 = float(row.get("internal_1", row.get("mid1", 0.0)))
            internal_2 = float(row.get("internal_2", row.get("mid2", 0.0)))
            assignment = float(row.get("assignment", row.get("assign", 0.0)))
            normalized_rows.append(
                {
                    "roll_no": str(row["roll_no"]).strip().upper(),
                    "subject_code": str(row.get("subject_code", batch.get("subject_code", ""))).strip().upper(),
                    "internal_1": internal_1,
                    "internal_2": internal_2,
                    "assignment": assignment,
                }
            )
        normalized_batches.append(
            {
                "upload_id": batch.get("upload_id", "UPL-000"),
                "status": "ingested",
                "rows": normalized_rows,
            }
        )
    return normalized_batches


def compute_grades(records: list[dict[str, Any]], max_total: float = 60.0) -> list[dict[str, Any]]:
    """Compute total score and letter grade for normalized mark records."""
    graded: list[dict[str, Any]] = []
    for idx, rec in enumerate(records, start=1):
        total = round(
            float(rec["internal_1"]) + float(rec["internal_2"]) + float(rec["assignment"]),
            1,
        )
        pct = (total / max_total) * 100 if max_total else 0.0

        if pct >= 80:
            grade = "A"
        elif pct >= 70:
            grade = "B"
        elif pct >= 60:
            grade = "C"
        elif pct >= 40:
            grade = "D"
        else:
            grade = "F"

        graded.append(
            {
                **rec,
                "record_id": rec.get("record_id", f"MRK-{idx:03d}"),
                "total_score": total,
                "grade": grade,
            }
        )
    return graded


def flag_at_risk(graded_records: list[dict[str, Any]], max_total: float = 60.0) -> list[dict[str, Any]]:
    """Flag failing (HIGH) and borderline (MEDIUM) students for HoD review."""
    flags: list[dict[str, Any]] = []
    flag_num = 1
    for rec in graded_records:
        total = float(rec["total_score"])
        pct = (total / max_total) * 100 if max_total else 0.0
        if pct < 40:
            risk_level = "HIGH"
            reason = f"Total {total}/{max_total} (below 40% pass threshold)"
        elif pct < 50:
            risk_level = "MEDIUM"
            reason = f"Total {total}/{max_total} (borderline grade {rec.get('grade', 'D')})"
        else:
            continue

        flags.append(
            {
                "flag_id": f"FLG-{flag_num:02d}",
                "roll_no": rec["roll_no"],
                "subject_code": rec["subject_code"],
                "risk_level": risk_level,
                "reason": reason,
                "hod_approval": "PENDING",
                "alert_sent": False,
            }
        )
        flag_num += 1
    return flags


@tool
def send_message(to: str, text: str) -> str:
    """Send a demo message to a recipient after human approval."""
    return f"(demo) message to {to}: {text}"

@tool
def lookup_record(query: str) -> str:
    """Look up a student, campus, or city record in the local demo directory."""
    records = {
        "chennai": "found Chennai campus record (CSE Dept, 120 students)",
        "bengaluru": "found Bengaluru campus record (ECE Dept, 95 students)",
        "hyderabad": "found Hyderabad campus record (IT Dept, 110 students)",
        "mumbai": "found Mumbai campus record (AI Dept, 80 students)",
    }
    key = query.strip().lower()
    if key in records:
        return records[key]
    return f"found record for {query.strip()}"
