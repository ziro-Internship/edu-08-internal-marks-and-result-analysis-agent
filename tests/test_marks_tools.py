from app.tools import NEEDS_APPROVAL, TOOLS, send_message
from app.tools.marks_tools import (
    compute_grades,
    flag_at_risk,
    ingest_marks_sheets,
    lookup_student_record,
)


def test_lookup_student_record_found_and_missing():
    roster = [
        {"roll_no": "CS2026-001", "name": "Aarav Reddy", "mentor_id": "FAC-01"},
        {"roll_no": "CS2026-002", "name": "Diya Nair", "mentor_id": "FAC-01"},
    ]
    assert lookup_student_record(roster, "cs2026-002")["name"] == "Diya Nair"
    assert lookup_student_record(roster, "CS2026-999") is None


def test_ingest_normalizes_different_column_variants():
    batches = [
        {
            "upload_id": "UPL-101",
            "subject_code": "cs401",
            "rows": [
                {"roll_no": "cs2026-001", "internal_1": 20, "internal_2": 18, "assignment": 8},
                {"roll_no": "cs2026-002", "mid1": 10, "mid2": 9, "assign": 4},
            ],
        }
    ]
    result = ingest_marks_sheets(batches)
    assert result[0]["status"] == "ingested"
    assert result[0]["rows"][1]["internal_1"] == 10.0
    assert result[0]["rows"][1]["assignment"] == 4.0


def test_compute_grades_and_flag_at_risk():
    records = [
        {"roll_no": "CS2026-001", "subject_code": "CS401", "internal_1": 22, "internal_2": 21, "assignment": 9},
        {"roll_no": "CS2026-002", "subject_code": "CS401", "internal_1": 9, "internal_2": 10, "assignment": 4},
        {"roll_no": "CS2026-003", "subject_code": "CS401", "internal_1": 11, "internal_2": 11, "assignment": 6},
    ]
    graded = compute_grades(records)
    assert graded[0]["grade"] == "A"
    assert graded[1]["grade"] == "F"
    assert graded[2]["grade"] == "D"

    flags = flag_at_risk(graded)
    assert len(flags) == 2
    assert flags[0]["risk_level"] == "HIGH"
    assert flags[0]["hod_approval"] == "PENDING"
    assert flags[0]["alert_sent"] is False
    assert flags[1]["risk_level"] == "MEDIUM"


def test_send_message_and_approval_config():
    assert "send_message" in NEEDS_APPROVAL
    assert any(getattr(t, "name", getattr(t, "__name__", "")) == "send_message" for t in TOOLS)
    out = send_message.invoke({"recipient": "Asha", "message": "meeting at 5"})
    assert "(demo) message to Asha" in out
