from typing import Any, Literal, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, StateGraph
from sqlalchemy.orm import Session

from app.agents.hcp_tools import (
    edit_interaction,
    get_hcp_profile,
    log_interaction,
    parse_chat_to_interaction,
    schedule_follow_up,
    search_medical_content,
    suggest_next_best_action,
)
from app.core.config import get_settings
from app.schemas import InteractionUpdate


class AgentState(TypedDict, total=False):
    message: str
    active_hcp_id: int | None
    route: str
    reply: str
    data: dict[str, Any]
    tool_used: str


class HCPInteractionAgent:
    """LangGraph orchestration layer for field-rep HCP interaction workflows."""

    def __init__(self, db: Session):
        self.db = db
        settings = get_settings()
        self.llm = None
        if settings.groq_api_key:
            self.llm = ChatGroq(api_key=settings.groq_api_key, model=settings.groq_model, temperature=0.2)
        self.graph = self._build_graph()

    def _build_graph(self):
        graph = StateGraph(AgentState)
        graph.add_node("classify_intent", self._classify_intent)
        graph.add_node("log_interaction", self._log_interaction)
        graph.add_node("edit_interaction", self._edit_interaction)
        graph.add_node("get_hcp_profile", self._get_hcp_profile)
        graph.add_node("suggest_next_best_action", self._suggest_next_best_action)
        graph.add_node("search_medical_content", self._search_medical_content)
        graph.add_node("schedule_follow_up", self._schedule_follow_up)

        graph.set_entry_point("classify_intent")
        graph.add_conditional_edges(
            "classify_intent",
            self._route,
            {
                "log_interaction": "log_interaction",
                "edit_interaction": "edit_interaction",
                "get_hcp_profile": "get_hcp_profile",
                "suggest_next_best_action": "suggest_next_best_action",
                "search_medical_content": "search_medical_content",
                "schedule_follow_up": "schedule_follow_up",
            },
        )
        for node in [
            "log_interaction",
            "edit_interaction",
            "get_hcp_profile",
            "suggest_next_best_action",
            "search_medical_content",
            "schedule_follow_up",
        ]:
            graph.add_edge(node, END)
        return graph.compile()

    def invoke(self, message: str, active_hcp_id: int | None = None) -> AgentState:
        return self.graph.invoke({"message": message, "active_hcp_id": active_hcp_id})

    def _classify_intent(self, state: AgentState) -> AgentState:
        message = state["message"].lower()
        route = "log_interaction"
        keyword_routes = [
            (("log", "record interaction", "capture interaction"), "log_interaction"),
            (("edit", "update", "correct", "change"), "edit_interaction"),
            (("next best", "recommend", "nba"), "suggest_next_best_action"),
            (("follow up", "schedule", "remind"), "schedule_follow_up"),
            (("content", "study", "guideline", "material"), "search_medical_content"),
            (("profile", "doctor detail", "relationship context"), "get_hcp_profile"),
        ]
        for keywords, candidate in keyword_routes:
            if any(keyword in message for keyword in keywords):
                route = candidate
                break

        if self.llm:
            prompt = [
                SystemMessage(
                    content=(
                        "Classify the rep request into one label only: log_interaction, "
                        "edit_interaction, get_hcp_profile, suggest_next_best_action, "
                        "search_medical_content, schedule_follow_up."
                    )
                ),
                HumanMessage(content=state["message"]),
            ]
            llm_route = self.llm.invoke(prompt).content.strip()
            if llm_route in {
                "log_interaction",
                "edit_interaction",
                "get_hcp_profile",
                "suggest_next_best_action",
                "search_medical_content",
                "schedule_follow_up",
            }:
                route = llm_route
        return {**state, "route": route}

    def _route(self, state: AgentState) -> Literal[
        "log_interaction",
        "edit_interaction",
        "get_hcp_profile",
        "suggest_next_best_action",
        "search_medical_content",
        "schedule_follow_up",
    ]:
        return state["route"]  # type: ignore[return-value]

    def _summarize(self, message: str) -> str | None:
        if not self.llm:
            return None
        prompt = [
            SystemMessage(
                content=(
                    "Summarize this HCP interaction in 2 concise CRM-ready sentences. "
                    "Extract clinical interest, objections, and agreed next step if present."
                )
            ),
            HumanMessage(content=message),
        ]
        return self.llm.invoke(prompt).content.strip()

    def _log_interaction(self, state: AgentState) -> AgentState:
        payload = parse_chat_to_interaction(state["message"], state.get("active_hcp_id"))
        result = log_interaction(self.db, payload, self._summarize(state["message"]))
        return {
            **state,
            "tool_used": "Log Interaction",
            "data": result,
            "reply": f"Interaction logged with {result['sentiment']} sentiment. Summary: {result['summary']}",
        }

    def _edit_interaction(self, state: AgentState) -> AgentState:
        words = state["message"].split()
        interaction_id = next((int(word) for word in words if word.isdigit()), 1)
        update = InteractionUpdate(discussion=state["message"], summary=self._summarize(state["message"]))
        result = edit_interaction(self.db, interaction_id, update)
        return {**state, "tool_used": "Edit Interaction", "data": result, "reply": "Interaction updated."}

    def _get_hcp_profile(self, state: AgentState) -> AgentState:
        result = get_hcp_profile(self.db, state.get("active_hcp_id") or 1)
        return {**state, "tool_used": "Get HCP Profile", "data": result, "reply": f"Loaded profile for {result.get('name', 'HCP')}."}

    def _suggest_next_best_action(self, state: AgentState) -> AgentState:
        result = suggest_next_best_action(self.db, state.get("active_hcp_id") or 1)
        return {
            **state,
            "tool_used": "Suggest Next Best Action",
            "data": result,
            "reply": result.get("next_best_action", "No recommendation available."),
        }

    def _search_medical_content(self, state: AgentState) -> AgentState:
        result = search_medical_content(state["message"])
        return {
            **state,
            "tool_used": "Search Medical Content",
            "data": result,
            "reply": f"Found {len(result['results'])} relevant content item(s).",
        }

    def _schedule_follow_up(self, state: AgentState) -> AgentState:
        result = schedule_follow_up(self.db, state.get("active_hcp_id") or 1, state["message"])
        return {**state, "tool_used": "Schedule Follow-Up", "data": result, "reply": result["status"]}


