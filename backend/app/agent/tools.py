"""
LangGraph Tools for the HCP Interaction Agent.

5 tools required by the assignment:
1. log_interaction      - captures a new HCP interaction (uses the LLM for entity
                           extraction + summarization when given free-form text)
2. edit_interaction     - modifies fields of an already logged interaction
3. analyze_sentiment    - classifies HCP sentiment (Positive / Neutral / Negative)
4. suggest_followups    - generates AI follow-up action suggestions
5. search_hcp           - looks up HCP / past-interaction history by name
"""
import json
import os
from typing import Optional

from langchain_core.tools import tool
from langchain_groq import ChatGroq

from app.database import SessionLocal
from app.models import Interaction, HCP

GROQ_MODEL = os.getenv("GROQ_MODEL", "gemma2-9b-it")


def _llm():
    return ChatGroq(model=GROQ_MODEL, temperature=0.2)


# ---------------------------------------------------------------------------
# Tool 1: LOG INTERACTION
# ---------------------------------------------------------------------------
@tool
def log_interaction(raw_text: str, hcp_name: Optional[str] = None) -> str:
    """Log a new HCP interaction from a free-form description (e.g. spoken/typed
    note like "Met Dr. Smith, discussed Product X efficacy, positive sentiment,
    shared brochure"). Uses the LLM to extract structured entities (HCP name,
    topics discussed, materials shared, samples, sentiment, outcomes) and saves
    a new interaction record to the database. Returns the created interaction
    as JSON, including the new interaction_id."""

    extraction_prompt = f"""
You are an entity-extraction engine for a pharma CRM. From the note below, extract
a JSON object with EXACTLY these keys (use null if not mentioned):
hcp_name, interaction_type (Meeting/Call/Email/Conference), topics_discussed,
materials_shared, samples_distributed, sentiment (Positive/Neutral/Negative),
outcomes.

Note: \"\"\"{raw_text}\"\"\"

Respond with ONLY the JSON object, no markdown fences, no commentary.
"""
    llm = _llm()
    result = llm.invoke(extraction_prompt)
    content = result.content.strip()
    content = content.replace("```json", "").replace("```", "").strip()

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        data = {
            "hcp_name": hcp_name or "Unknown HCP",
            "interaction_type": "Meeting",
            "topics_discussed": raw_text,
            "materials_shared": None,
            "samples_distributed": None,
            "sentiment": "Neutral",
            "outcomes": None,
        }

    final_hcp_name = hcp_name or data.get("hcp_name") or "Unknown HCP"

    db = SessionLocal()
    try:
        interaction = Interaction(
            hcp_name=final_hcp_name,
            interaction_type=data.get("interaction_type") or "Meeting",
            topics_discussed=data.get("topics_discussed"),
            materials_shared=data.get("materials_shared"),
            samples_distributed=data.get("samples_distributed"),
            sentiment=data.get("sentiment") or "Neutral",
            outcomes=data.get("outcomes"),
            ai_summary=f"Auto-logged from chat note: {raw_text[:200]}",
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)

        return json.dumps({
            "status": "success",
            "interaction_id": interaction.id,
            "hcp_name": interaction.hcp_name,
            "interaction_type": interaction.interaction_type,
            "topics_discussed": interaction.topics_discussed,
            "materials_shared": interaction.materials_shared,
            "samples_distributed": interaction.samples_distributed,
            "sentiment": interaction.sentiment,
            "outcomes": interaction.outcomes,
        })
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 2: EDIT INTERACTION
# ---------------------------------------------------------------------------
@tool
def edit_interaction(interaction_id: int, updates_json: str) -> str:
    """Edit/modify an already-logged interaction. `updates_json` must be a JSON
    string containing only the fields to change, e.g.
    '{"sentiment": "Positive", "outcomes": "Agreed to a follow-up call"}'.
    Valid fields: hcp_name, interaction_type, date, time, attendees,
    topics_discussed, materials_shared, samples_distributed, sentiment,
    outcomes, followup_actions. Returns the updated interaction as JSON."""

    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"status": "error", "message": f"Interaction {interaction_id} not found"})

        try:
            updates = json.loads(updates_json)
        except json.JSONDecodeError:
            return json.dumps({"status": "error", "message": "updates_json was not valid JSON"})

        allowed_fields = {
            "hcp_name", "interaction_type", "date", "time", "attendees",
            "topics_discussed", "materials_shared", "samples_distributed",
            "sentiment", "outcomes", "followup_actions",
        }
        for key, value in updates.items():
            if key in allowed_fields:
                setattr(interaction, key, value)

        db.commit()
        db.refresh(interaction)

        return json.dumps({
            "status": "success",
            "interaction_id": interaction.id,
            "updated_fields": list(updates.keys()),
        })
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 3: ANALYZE SENTIMENT
# ---------------------------------------------------------------------------
@tool
def analyze_sentiment(text: str) -> str:
    """Analyze free-form interaction notes and classify the HCP's observed or
    inferred sentiment as exactly one of: Positive, Neutral, Negative. Returns
    a JSON string with 'sentiment' and a one-line 'reason'."""

    llm = _llm()
    prompt = (
        "Classify the sentiment of the Healthcare Professional (HCP) described "
        "in the following field-rep note as exactly one of Positive, Neutral, "
        "or Negative. Respond ONLY as JSON: {\"sentiment\": \"...\", \"reason\": \"...\"}.\n\n"
        f"Note: \"\"\"{text}\"\"\""
    )
    result = llm.invoke(prompt)
    content = result.content.strip().replace("```json", "").replace("```", "").strip()
    try:
        json.loads(content)
        return content
    except json.JSONDecodeError:
        return json.dumps({"sentiment": "Neutral", "reason": "Could not confidently parse note."})


# ---------------------------------------------------------------------------
# Tool 4: SUGGEST FOLLOW-UPS
# ---------------------------------------------------------------------------
@tool
def suggest_followups(interaction_id: int) -> str:
    """Given an interaction_id already stored in the database, use the LLM to
    generate 2-4 concrete AI-suggested follow-up actions for the sales rep
    (e.g. 'Schedule follow-up meeting in 2 weeks', 'Send OncoBoost Phase III
    PDF'). Saves the suggestions on the interaction and returns them as a JSON
    list of strings."""

    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"status": "error", "message": f"Interaction {interaction_id} not found"})

        llm = _llm()
        prompt = f"""
You are a pharma sales-enablement assistant. Based on this HCP interaction, suggest
2 to 4 short, concrete next-step follow-up actions for the field rep.

HCP: {interaction.hcp_name}
Topics discussed: {interaction.topics_discussed}
Sentiment: {interaction.sentiment}
Outcomes: {interaction.outcomes}
Materials shared: {interaction.materials_shared}

Respond ONLY as a JSON array of short strings, e.g.
["Schedule follow-up meeting in 2 weeks", "Send OncoBoost Phase III PDF"]
"""
        result = llm.invoke(prompt)
        content = result.content.strip().replace("```json", "").replace("```", "").strip()

        try:
            suggestions = json.loads(content)
        except json.JSONDecodeError:
            suggestions = [content]

        interaction.ai_suggested_followups = json.dumps(suggestions)
        db.commit()

        return json.dumps({"status": "success", "interaction_id": interaction_id, "suggestions": suggestions})
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 5: SEARCH HCP
# ---------------------------------------------------------------------------
@tool
def search_hcp(query: str) -> str:
    """Search for an HCP by (partial) name and return their profile plus a short
    history of past interactions logged in the CRM. Useful for the rep to check
    context before logging a new interaction."""

    db = SessionLocal()
    try:
        hcps = db.query(HCP).filter(HCP.name.ilike(f"%{query}%")).all()
        past_interactions = (
            db.query(Interaction)
            .filter(Interaction.hcp_name.ilike(f"%{query}%"))
            .order_by(Interaction.created_at.desc())
            .limit(5)
            .all()
        )

        return json.dumps({
            "matched_hcps": [{"id": h.id, "name": h.name, "specialty": h.specialty, "hospital": h.hospital} for h in hcps],
            "recent_interactions": [
                {
                    "id": i.id,
                    "date": i.date,
                    "sentiment": i.sentiment,
                    "topics_discussed": i.topics_discussed,
                }
                for i in past_interactions
            ],
        })
    finally:
        db.close()


ALL_TOOLS = [log_interaction, edit_interaction, analyze_sentiment, suggest_followups, search_hcp]
