from app.prompts import SYSTEM_PROMPT, AnalysisSummary, get_agent_prompt


def test_system_prompt_mentions_core_tools_and_approval():
    for tool_name in [
        "ingest_marks_sheets",
        "compute_grades",
        "flag_at_risk",
        "lookup_student_record",
        "send_message",
    ]:
        assert tool_name in SYSTEM_PROMPT
    assert "approval" in SYSTEM_PROMPT.lower()


def test_agent_prompt_formats_messages():
    prompt = get_agent_prompt()
    formatted = prompt.format_messages(messages=[("human", "Analyze CS401 marks")])
    assert formatted[0].content == SYSTEM_PROMPT
    assert "Analyze CS401 marks" in formatted[1].content


def test_analysis_summary_structured_output():
    summary = AnalysisSummary(
        subject_code="CS401",
        total_flagged=2,
        high_risk_count=1,
        medium_risk_count=1,
        next_action="Request HoD approval before alerting mentors.",
    )
    assert summary.subject_code == "CS401"
    assert summary.total_flagged == 2
