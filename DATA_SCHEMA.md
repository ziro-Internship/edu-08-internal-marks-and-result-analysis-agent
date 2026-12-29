# Data schema (Day 3)

All data is synthetic. No real people.

## Tables

### `students`

| Field | Type | Example | Notes |
| :--- | :--- | :--- | :--- |
| `roll_no` | text | CS2026-001 | primary key, unique student ID |
| `name` | text | Aarav Reddy | fake |
| `semester` | integer | 4 | current semester |
| `mentor_id` | text | FAC-01 | assigned faculty mentor |
| `parent_contact` | text | parent001@example.com | fake email placeholder |

### `raw_marks_uploads`

| Field | Type | Example | Notes |
| :--- | :--- | :--- | :--- |
| `upload_id` | text | UPL-101 | primary key, batch ID |
| `faculty_id` | text | FAC-01 | submitting faculty ID |
| `subject_code` | text | CS401 | course code |
| `file_name` | text | cs401_mid1_v1.xlsx | original uploaded sheet |
| `detected_format` | text | variant_a_split_cols | layout detected during ingest |
| `status` | text | ingested | pending, ingested, or error |

### `normalized_marks`

| Field | Type | Example | Notes |
| :--- | :--- | :--- | :--- |
| `record_id` | text | MRK-001 | primary key |
| `roll_no` | text | CS2026-001 | links to students |
| `subject_code` | text | CS401 | course code |
| `internal_1` | float | 22.0 | max 25 |
| `internal_2` | float | 21.0 | max 25 |
| `assignment` | float | 9.0 | max 10 |
| `total_score` | float | 52.0 | computed total out of 60 |
| `grade` | text | A | A, B, C, D, or F |

### `at_risk_flags`

| Field | Type | Example | Notes |
| :--- | :--- | :--- | :--- |
| `flag_id` | text | FLG-01 | primary key |
| `roll_no` | text | CS2026-002 | links to students |
| `subject_code` | text | CS401 | weak or failing subject |
| `risk_level` | text | HIGH | HIGH (failing) or MEDIUM (borderline) |
| `reason` | text | Total 25/60 (below 40%) | explanation for HoD review |
| `hod_approval` | text | PENDING | PENDING, APPROVED, or REJECTED |
| `alert_sent` | boolean | false | true only after HoD approval |

## Sample rows

### `students`
| roll_no | name | semester | mentor_id | parent_contact |
| :--- | :--- | :--- | :--- | :--- |
| CS2026-001 | Aarav Reddy | 4 | FAC-01 | parent001@example.com |
| CS2026-002 | Diya Nair | 4 | FAC-01 | parent002@example.com |
| CS2026-003 | Rohan Verma | 4 | FAC-02 | parent003@example.com |
| CS2026-004 | Ananya Rao | 4 | FAC-02 | parent004@example.com |

### `raw_marks_uploads`
| upload_id | faculty_id | subject_code | file_name | detected_format | status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| UPL-101 | FAC-01 | CS401 | cs401_mid1_v1.xlsx | variant_a_split_cols | ingested |
| UPL-102 | FAC-02 | CS402 | dbms_marks_final.xlsx | variant_b_combined | ingested |
| UPL-103 | FAC-03 | CS403 | os_internals_draft.xlsx | variant_a_split_cols | pending |

### `normalized_marks`
| record_id | roll_no | subject_code | internal_1 | internal_2 | assignment | total_score | grade |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| MRK-001 | CS2026-001 | CS401 | 22.0 | 21.0 | 9.0 | 52.0 | A |
| MRK-002 | CS2026-002 | CS401 | 9.0 | 11.0 | 5.0 | 25.0 | F |
| MRK-003 | CS2026-003 | CS402 | 12.0 | 10.0 | 6.0 | 28.0 | D |
| MRK-004 | CS2026-004 | CS401 | 18.0 | 19.0 | 8.0 | 45.0 | B |

### `at_risk_flags`
| flag_id | roll_no | subject_code | risk_level | reason | hod_approval | alert_sent |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| FLG-01 | CS2026-002 | CS401 | HIGH | Total 25/60 (below 40% pass threshold) | PENDING | false |
| FLG-02 | CS2026-003 | CS402 | MEDIUM | Total 28/60 (borderline D grade) | APPROVED | false |
| FLG-03 | CS2026-002 | CS402 | HIGH | Total 22/60 (below 40% pass threshold) | PENDING | false |

## How tables connect

- `normalized_marks.roll_no` -> `students.roll_no`
- `at_risk_flags.roll_no` -> `students.roll_no`
- `normalized_marks.subject_code` -> `raw_marks_uploads.subject_code`
- `at_risk_flags.subject_code` -> `normalized_marks.subject_code`
