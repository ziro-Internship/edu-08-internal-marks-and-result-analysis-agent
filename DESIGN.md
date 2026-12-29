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
