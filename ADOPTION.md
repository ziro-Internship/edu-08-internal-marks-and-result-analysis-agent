# Adoption kit (Day 17)

How a real business can start using this agent in about an hour.

1. Copy `config/client.yaml` and fill in the business's details.
2. Load their data in the format in `DATA_SCHEMA.md`.
3. Set the model and keys in `.env`.
4. `docker compose up --build`
5. Connect their channel (WhatsApp / web chat / Telegram).

## Swap test

To verify a second client can run on the same code with only config changes:

- **Client 1 (default):** `college-cs-dept` (`Department of Computer Science (Demo)`) — `max_total: 60.0`, `pass_percentage: 40.0`, `send_message` gated by HoD approval.
- **Client 2 (swapped config):** `ece-dept` (`ECE Demo`) — `pass_percentage: 45.0`, same LangGraph code (`app/graph.py`) and tools (`app/tools/`), zero code edits required.
- **Verification command:**
  ```bash
  pytest -q
