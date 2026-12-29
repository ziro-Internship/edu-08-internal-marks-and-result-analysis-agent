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
```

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

