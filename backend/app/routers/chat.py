from fastapi import APIRouter, Depends
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Interaction
from app.schemas import ChatRequest, ChatResponse, InteractionOut
from app.agent.graph import hcp_agent_graph

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
def chat_with_agent(payload: ChatRequest, db: Session = Depends(get_db)):
    """
    Main entry point for the "Log interaction via chat" panel.
    Sends the rep's free-form message through the LangGraph agent, which
    decides which of the 5 tools (if any) to invoke.
    """
    user_message = payload.message
    if payload.interaction_id:
        user_message += f"\n\n(Context: this refers to interaction_id={payload.interaction_id})"

    result = hcp_agent_graph.invoke({"messages": [HumanMessage(content=user_message)]})

    messages = result["messages"]

    tool_calls_made = []
    touched_interaction_id = payload.interaction_id

    for m in messages:
        if isinstance(m, AIMessage) and getattr(m, "tool_calls", None):
            for tc in m.tool_calls:
                tool_calls_made.append(tc["name"])
        if isinstance(m, ToolMessage):
            # Try to pick up an interaction_id created/edited by a tool call
            import json
            try:
                data = json.loads(m.content)
                if isinstance(data, dict) and "interaction_id" in data:
                    touched_interaction_id = data["interaction_id"]
            except (json.JSONDecodeError, TypeError):
                pass

    final_reply = messages[-1].content if messages else "Sorry, I couldn't process that."

    interaction_out = None
    if touched_interaction_id:
        interaction = db.query(Interaction).filter(Interaction.id == touched_interaction_id).first()
        if interaction:
            interaction_out = InteractionOut.model_validate(interaction)

    return ChatResponse(reply=final_reply, tool_calls=tool_calls_made, interaction=interaction_out)
