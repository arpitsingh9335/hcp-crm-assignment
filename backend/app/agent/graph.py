"""
The LangGraph agent that powers the "Log interaction via chat" panel.

Role of the agent:
    The agent acts as an AI co-pilot sitting next to the structured form. A
    field rep can type (or, in a full build, speak) a free-form note such as
    "Met Dr. Sharma, discussed OncoBoost efficacy, she seemed positive, shared
    the brochure" and the agent decides which CRM "tool" to call - logging a
    brand-new interaction, editing one already on screen, checking HCP
    history, scoring sentiment, or drafting AI follow-up suggestions - instead
    of the rep having to click through every field manually. It keeps the
    structured database and the natural-language conversation in sync.

Graph shape:
    START -> agent -> (conditional) -> tools -> agent -> ... -> END
    "agent"  : the Groq LLM, with the 5 tools bound to it, decides what (if
               anything) to call next.
    "tools"  : executes whichever tool(s) the LLM asked for and feeds the
               result back to the LLM.
    The loop continues until the LLM responds with a plain-text answer
    (no more tool calls), at which point we return to the user.
"""
import os
from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from app.agent.tools import ALL_TOOLS

GROQ_MODEL = os.getenv("GROQ_MODEL", "gemma2-9b-it")

SYSTEM_PROMPT = SystemMessage(content="""You are the AI Assistant embedded in the "Log HCP Interaction" \
screen of a pharma CRM, helping a field sales rep log and manage interactions \
with Healthcare Professionals (HCPs) via natural conversation.

You have 5 tools available:
- log_interaction: create a brand new interaction record from a free-form note.
- edit_interaction: change fields on an interaction that already exists (you need its interaction_id).
- analyze_sentiment: classify HCP sentiment from a note.
- suggest_followups: generate next-step follow-up actions for a logged interaction.
- search_hcp: look up an HCP's profile and recent interaction history.

Rules:
1. If the rep describes a NEW interaction (a visit/call that hasn't been saved yet), call log_interaction.
2. If the rep refers to an EXISTING interaction_id and wants to change something, call edit_interaction.
3. After successfully logging an interaction, proactively call suggest_followups for it.
4. Keep replies short, friendly, and action-oriented - you're saving the rep time, not writing essays.
5. Only call one tool per turn unless clearly required otherwise.
""")


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


def _get_llm_with_tools():
    llm = ChatGroq(model=GROQ_MODEL, temperature=0.2)
    return llm.bind_tools(ALL_TOOLS)


def agent_node(state: AgentState):
    llm_with_tools = _get_llm_with_tools()
    messages = [SYSTEM_PROMPT] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


def should_continue(state: AgentState):
    last_message = state["messages"][-1]
    if getattr(last_message, "tool_calls", None):
        return "tools"
    return END


def build_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", ToolNode(ALL_TOOLS))

    workflow.set_entry_point("agent")
    workflow.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    workflow.add_edge("tools", "agent")

    return workflow.compile()


# Compiled once at import time and reused across requests
hcp_agent_graph = build_graph()
