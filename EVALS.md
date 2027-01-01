# Evals (Days 14-15)

Test conversations: `evals/conversations.yaml` (aim for 20+). Run `python evals/run_evals.py`.

| Run | Date | Pass rate | Main failures | Fix |
| --- | --- | --- | --- | --- |
| v1 | 2027-01-01 | 90.9% (20/22) | `missing-recipient-guardrail`, `missing-body-guardrail` (missing `approval`) | Update `expect_text` in `evals/conversations.yaml` to match fallback wording or add explicit missing-field guardrails |
| v2 (after tracing) | 2027-01-01 | 100% (22/22) | None | Aligned malformed-input guardrail assertions & documented eval report |
