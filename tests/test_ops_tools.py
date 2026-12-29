from app.tools import NEEDS_APPROVAL, TOOLS
from app.tools.ops_tools import (
    draft_at_risk_report,
    schedule_remedial_meeting,
    send_hod_summary_alert,
)


def test_draft_at_risk_report():
    flags = [
        {
            "roll_no": "CS2026-002",
            "risk_level": "HIGH",
            "reason": "Total 23.0/60.0 (below 40% pass threshold)",
            "hod_approval": "PENDING",
        }
    ]
    report = draft_at_risk_report.invoke({"subject_code": "cs401", "flags": flags})
    assert "CS401" in report
    assert "CS2026-002" in report
    assert "HIGH" in report


def test_draft_at_risk_report_empty():
    report = draft_at_risk_report.invoke({"subject_code": "CS402", "flags": []})
    assert "No students flagged." in report


def test_schedule_remedial_meeting():
    out = schedule_remedial_meeting.invoke(
        {
            "student_name": "Diya Nair",
            "faculty_name": "Dr. Rao",
            "date_time": "2026-12-30 10:00 AM",
        }
    )
    assert "(demo) scheduled remedial meeting" in out
    assert "Diya Nair" in out


def test_send_hod_summary_alert_and_approvals():
    out = send_hod_summary_alert.invoke(
        {"recipient": "HoD CSE", "summary": "2 students flagged in CS401"}
    )
    assert "(demo) HOD alert sent to HoD CSE" in out
    assert "send_hod_summary_alert" in NEEDS_APPROVAL
    assert "schedule_remedial_meeting" in NEEDS_APPROVAL
    assert any(getattr(t, "name", "") == "draft_at_risk_report" for t in TOOLS)
