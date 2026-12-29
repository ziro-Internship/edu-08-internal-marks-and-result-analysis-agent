# Data card (Day 4)

- **What:** Synthetic college internal marks dataset (`students`, `raw_marks_uploads`, `normalized_marks`, and `at_risk_flags`) for testing multi-format Excel ingestion, grading, and HoD approval gates.
- **How made:** `scripts/generate_data.py` (`Faker` `en_IN`, `seed 42`) — no external LLM required.
- **Rows:** 20 students, 3 upload batches, 40 normalized mark records, and variable at-risk flags depending on seeded scores.
- **Real data?** No. Every name, number, contact, and record is fake.
- **Known gaps:** Does not yet export separate `.xlsx` files for each faculty format variant (`variant_a_split_cols` vs `variant_b_combined`) or simulate missing/duplicate roll numbers.
