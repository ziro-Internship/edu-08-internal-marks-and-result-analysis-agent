import json
import random
from pathlib import Path
from faker import Faker

SEED = 42
random.seed(SEED)
fake = Faker("en_IN")
Faker.seed(SEED)

out_dir = Path("data")
out_dir.mkdir(parents=True, exist_ok=True)

mentors = ["FAC-01", "FAC-02", "FAC-03"]
subjects = [
    ("CS401", "variant_a_split_cols", "cs401_mid1_v1.xlsx"),
    ("CS402", "variant_b_combined", "dbms_marks_final.xlsx"),
    ("CS403", "variant_a_split_cols", "os_internals_draft.xlsx"),
]

students = []
for i in range(1, 21):
    roll = f"CS2026-{i:03d}"
    students.append({
        "roll_no": roll,
        "name": fake.name(),
        "semester": 4,
        "mentor_id": mentors[i % len(mentors)],
        "parent_contact": f"parent{i:03d}@example.com",
    })

uploads = [
    {
        "upload_id": f"UPL-{101 + idx}",
        "faculty_id": mentors[idx],
        "subject_code": subj,
        "file_name": fname,
        "detected_format": fmt,
        "status": "ingested" if idx < 2 else "pending",
    }
    for idx, (subj, fmt, fname) in enumerate(subjects)
]

marks = []
flags = []
flag_idx = 1
rec_idx = 1

for s in students:
    for subj, _, _ in subjects[:2]:
        i1 = round(random.uniform(7, 25), 1)
        i2 = round(random.uniform(8, 25), 1)
        asg = round(random.uniform(4, 10), 1)
        total = round(i1 + i2 + asg, 1)
        if total < 24:
            grade, risk = "F", "HIGH"
        elif total < 30:
            grade, risk = "D", "MEDIUM"
        elif total < 40:
            grade, risk = "C", None
        elif total < 50:
            grade, risk = "B", None
        else:
            grade, risk = "A", None

        marks.append({
            "record_id": f"MRK-{rec_idx:03d}",
            "roll_no": s["roll_no"],
            "subject_code": subj,
            "internal_1": i1,
            "internal_2": i2,
            "assignment": asg,
            "total_score": total,
            "grade": grade,
        })
        rec_idx += 1

        if risk:
            flags.append({
                "flag_id": f"FLG-{flag_idx:02d}",
                "roll_no": s["roll_no"],
                "subject_code": subj,
                "risk_level": risk,
                "reason": f"Total {total}/60 ({'below 40% pass threshold' if risk == 'HIGH' else 'borderline D grade'})",
                "hod_approval": "PENDING",
                "alert_sent": False,
            })
            flag_idx += 1

(out_dir / "synthetic_dataset.json").write_text(
    json.dumps(
        {
            "seed": SEED,
            "students": students,
            "raw_marks_uploads": uploads,
            "normalized_marks": marks,
            "at_risk_flags": flags,
        },
        indent=2,
    ),
    encoding="utf-8",
)
print(f"Generated {len(students)} students, {len(marks)} mark rows, {len(flags)} flags.")
