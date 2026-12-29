# Agent design (Day 5)

## Graph
```mermaid
flowchart TD
    START([START]) --> ingest[ingest_marks_sheets]
    ingest --> compute[compute_grades]
    compute --> flag[flag_at_risk]
    flag --> route{Any at-risk flags?}
    route -- No --> reply[send_summary_reply]
    route -- Yes --> approval[hod_approval_gate]
    approval -- Approved --> notify[send_mentor_and_parent_alerts]
    approval -- Rejected --> hold[hold_for_recheck]
    notify --> reply
    hold --> reply
    reply --> END([END])

## State

| Key | What it holds |
| :--- | :--- |
| `messages` | Chat/request history and agent reasoning trace |
| `uploads` | Incoming faculty Excel/CSV batch metadata and detected format variants |
| `normalized_marks` | Unified marks records, totals out of 60, and computed grades |
| `at_risk_flags` | Students flagged as `HIGH` or `MEDIUM` risk with reasons |
| `pending_action` | Proposed outreach batch (mentor summary / parent alert) awaiting HoD review |
| `approved` | Boolean or decision (`PENDING` / `APPROVED` / `REJECTED`) set by the HoD |
| `final_reply` | Summary response returned after routing or approval |

## Tools

| Tool | What it does | Needs approval? |
| :--- | :--- | :--- |
| `ingest_marks_sheets` | Parses multi-format Excel/CSV sheets into `raw_marks_uploads` and staging rows | no |
| `compute_grades` | Calculates totals, averages, and letter grades into `normalized_marks` | no |
| `flag_at_risk` | Identifies failing/borderline students and populates `at_risk_flags` | no |
| `lookup_student_record` | Reads synthetic roster and mentor mappings from `students` | no |
| `send_message` | Sends approved mentor summaries or parent remedial alerts | yes |

## Human approval points

- **Before any external parent or mentor alert (`send_message`):** The HoD must review the `at_risk_flags` list, verify roll numbers/grades against source sheets, and explicitly approve (`hod_approval_gate`). This prevents false alarms, wrong recipients, and premature outreach before remedial plans are set.

## What the agent must never do

- Never send messages or alerts to parents or mentors without explicit HoD approval.
- Never fabricate, alter, or guess student marks or grades to meet thresholds.
- Never expose real PII, API keys, `.env` secrets, or unapproved drafts in logs or replies.

### 3. Day 5 Portal Form Answers
* **Commit or pull request link:** Paste the commit link after committing `DESIGN.md`[cite: 15, 16].
* **What I built today:** Designed the LangGraph workflow, state keys, tool contracts, and human-in-the-loop approval gate in `DESIGN.md` for the Internal Marks & Result Analysis Agent[cite: 15, 16].
* **What's blocking me (or None):** None[cite: 15]
* **What I'll do next:** Implement the `ingest_marks_sheets`, `compute_grades`, and `flag_at_risk` tools and wire up the state graph in code[cite: 15].
* **LinkedIn post link for Day 4:** Paste your published Day 4 LinkedIn post URL[cite: 14, 15].
