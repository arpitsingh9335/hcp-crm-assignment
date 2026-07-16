# HCP CRM - Backend (FastAPI + LangGraph + Groq)

## Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# open .env and paste your Groq API key (https://console.groq.com/keys)
```

## Run

```bash
uvicorn app.main:app --reload --port 8000
```

- API docs (Swagger): http://localhost:8000/docs
- The default DB is SQLite (`hcp_crm.db`, created automatically). To use
  Postgres/MySQL instead, just change `DATABASE_URL` in `.env`.

## Endpoints

| Method | Path                          | Purpose                                   |
|--------|-------------------------------|--------------------------------------------|
| POST   | `/api/interactions/`          | Create interaction (structured form)        |
| GET    | `/api/interactions/`          | List all interactions                        |
| GET    | `/api/interactions/{id}`      | Get one interaction                          |
| PUT    | `/api/interactions/{id}`      | Edit an interaction (structured form)        |
| DELETE | `/api/interactions/{id}`      | Delete an interaction                        |
| POST   | `/api/chat/`                  | Talk to the LangGraph AI agent               |

## LangGraph Agent

See `app/agent/graph.py` and `app/agent/tools.py`.

The agent is a small `StateGraph` with two nodes, `agent` (Groq LLM with tools
bound) and `tools` (executes whichever tool the LLM picked). It loops
`agent -> tools -> agent` until the LLM replies with plain text.

**5 tools:**
1. `log_interaction` - extracts structured fields from a free-form note via the LLM and saves a new interaction.
2. `edit_interaction` - updates fields on an already-logged interaction.
3. `analyze_sentiment` - classifies HCP sentiment (Positive/Neutral/Negative).
4. `suggest_followups` - generates AI follow-up action suggestions for a logged interaction.
5. `search_hcp` - looks up an HCP's profile + recent interaction history.

Try it via `/docs` or straight from the frontend chat panel, e.g.:

> "Met Dr. Sharma, discussed OncoBoost efficacy, she seemed positive, shared the brochure"
