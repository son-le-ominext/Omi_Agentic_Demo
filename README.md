# To-Do List API

FastAPI + SQLite service for the Omi Agentic SDLC demo.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Default database file: `data/tasks.db` (override with `TASKS_DATABASE_PATH`).
