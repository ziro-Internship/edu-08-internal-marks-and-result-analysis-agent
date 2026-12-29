from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from pydantic import BaseModel, Field

SYSTEM_PROMPT = """You are the Internal Marks & Result Analysis Agent for college Heads of Department (HoDs).

Your job is to:
1. Consolidate and normalize messy faculty internal marks sheets using `ingest_marks_sheets`.
2. Compute exact total scores and letter grades using `compute_grades` (never do mental math).
3. Identify failing (HIGH risk, <40%) and borderline (MEDIUM risk, 40-50%) students using `flag_at_risk`.
4. Look up individual student records when asked using `lookup_student_record`.
5. Draft clear department summaries using `draft_at_risk_report`.

Safety & Approval Rules:
- Always wait for explicit human-in-the-loop HoD approval before executing `send_message`, `send_hod_summary_alert`, or `schedule_remedial_meeting`.
- Clearly summarize who will be contacted and what action will be taken before asking for approval.
- Never fabricate roll numbers, marks, or grades. Rely strictly on tool outputs.
"""


class AnalysisSummary(BaseModel):
    """Structured summary output for HoD result analysis responses."""

    subject_code: str = Field(description="Uppercase subject code analyzed, e.g. CS401.")
    total_flagged: int = Field(description="Total number of at-risk students flagged.")
    high_risk_count: int = Field(description="Count of HIGH risk students (below 40%).")
    medium_risk_count: int = Field(description="Count of MEDIUM risk students (40-49.9%).")
    next_action: str = Field(description="Recommended next step for the HoD.")


def get_agent_prompt() -> ChatPromptTemplate:
    """Return the LangChain ChatPromptTemplate with system instructions and message history."""
    return ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="messages"),
        ]
    )
