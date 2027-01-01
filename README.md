# Edu-08 · Internal Marks & Result Analysis Agent

> One line: consolidates messy internal marks sheets, computes grades and at-risk flags, and holds outbound messages for HoD approval.

Built in the **Ziro.digital 20-Day Agent Internship**.

## Who uses it
Heads of Department (HoDs) and faculty mentors across college departments who currently spend hours manually normalizing inconsistent faculty Excel sheets, computing totals, and catching at-risk students too late for remedial support. Full detail in [PROBLEM.md](PROBLEM.md).

## What it does
- Normalizes multi-format internal marks uploads (`ingest_marks_sheets`) and looks up student/campus records (`lookup_record`, `lookup_student_record`)
- Computes totals, percentages, letter grades (`compute_grades`), and `HIGH`/`MEDIUM` risk flags (`flag_at_risk`) with local doc retrieval (RAG) and `MemorySaver` state
- Pauses risky actions (`send_message`, `send_hod_summary_alert`, `schedule_remedial_meeting`) for explicit human-in-the-loop HoD approval before execution

## How it works
`app/graph.py` compiles a LangGraph `StateGraph` over `AgentState` with a `MemorySaver` checkpointer, local RAG over project docs, input/argument guardrails, and an approval gate before executing side-effect tools.

```
START -> agent -> (tool call?) -> approval -> tools -> agent -> END
```

## Run it
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # add your model + key (optional: works offline without)
python scripts/generate_data.py --rows 200
python -m app.graph             # chat in the terminal
uvicorn app.api:app --reload    # or run the API on http://localhost:8000
```

## Tests and evals
```bash
pytest -q
python evals/run_evals.py       # writes evals/report.md
```

## Deploy
```bash
docker compose up --build
```
Live demo: `<link>` · Demo video: `<link>`

## Repo map
| Path | What | Day |
|---|---|---|
| `PROBLEM.md` | Users, pain, user stories | 2 |
| `DATA_SCHEMA.md` | Tables, fields, sample rows | 3 |
| `scripts/generate_data.py`, `data/`, `DATA_CARD.md` | Synthetic data | 4 |
| `DESIGN.md` | Graph diagram, state, tools, approvals | 5 |
| `app/tools/` + `tests/` | Tools with tests | 6-7 |
| `app/prompts/`, `app/llm.py` | Prompts and model | 8 |
| `app/graph.py`, `app/state.py` | The agent graph | 9-11 |
| `app/api.py` | Channel / API | 12 |
| `EVALS.md`, `evals/` | Test conversations and pass rate | 14-15 |
| `Dockerfile`, `docker-compose.yml` | Deploy | 16 |
| `ADOPTION.md`, `config/client.yaml` | Adoption kit | 17 |

## Rules
- Never commit `.env`, API keys or real people's data.
- Risky actions (messages, payments) wait for a human "yes".
