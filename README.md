# AI-First CRM · HCP Module — Log Interaction Screen

Assignment submission: a "Log HCP Interaction" screen for field sales reps,
with **both** a structured form and a conversational (chat) interface, backed
by a LangGraph agent running on Groq.

## What's inside

```
hcp-crm-assignment/
  backend/     FastAPI + LangGraph + Groq + SQLAlchemy (MySQL/Postgres/SQLite)
  frontend/    React + Redux Toolkit UI, Google Inter font
```

## Quick start

**1. Backend**
```bash
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # then paste your Groq API key into .env
uvicorn app.main:app --reload --port 8000
```

**2. Frontend** (new terminal)
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The backend must be running on port 8000.

Get a free Groq API key at https://console.groq.com/keys — the agent uses
`gemma2-9b-it` by default (configurable via `GROQ_MODEL` in `backend/.env`).

## How it works

- **Structured form** (left panel): standard CRM fields — HCP name, type,
  date/time, attendees, topics, materials/samples, sentiment, outcomes,
  follow-up actions. Saves directly via REST (`/api/interactions`).
- **AI chat panel** (right panel): a rep types a free-form note. This goes to
  `/api/chat`, which runs a **LangGraph** agent (Groq LLM + 5 tools). The
  agent decides whether to log a new interaction, edit an existing one,
  check HCP history, score sentiment, or suggest follow-ups — then the
  result is written back into the same structured form via Redux, so both
  interfaces always describe the one record.

### The 5 LangGraph tools (`backend/app/agent/tools.py`)
1. `log_interaction` — extracts structured fields from free text via the LLM, saves a new record.
2. `edit_interaction` — updates fields on an already-logged interaction.
3. `analyze_sentiment` — classifies HCP sentiment (Positive/Neutral/Negative).
4. `suggest_followups` — generates AI follow-up action suggestions.
5. `search_hcp` — looks up an HCP's profile + recent interaction history.

See `backend/app/agent/graph.py` for the graph itself (`agent -> tools -> agent`
loop) and full docstrings on the agent's role.

## Recording your demo video

Suggested flow for the 10–15 min walkthrough:
1. Show the empty Log Interaction screen (frontend tour).
2. Type a note in the AI chat panel, e.g. *"Met Dr. Sharma, discussed
   OncoBoost efficacy, she seemed positive, shared the brochure"* → show
   `log_interaction` firing and the form auto-filling.
3. Ask the assistant to change something, e.g. *"change the sentiment to
   Neutral"* → show `edit_interaction`.
4. Ask *"what should I follow up on?"* → show `suggest_followups` populating
   the AI Suggested Follow-ups box.
5. Ask *"look up Dr. Sharma"* → show `search_hcp`.
6. Fill/submit a fresh interaction via the plain structured form too.
7. Briefly walk through the code structure (this README + the two `README.md`
   files inside `backend/` and `frontend/`).
