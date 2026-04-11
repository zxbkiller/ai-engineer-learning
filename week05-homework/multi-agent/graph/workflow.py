"""LangGraph工作流定义"""
from langgraph.graph import StateGraph, END
from agents.research import create_research_agent
from agents.writing import create_writing_agent
from agents.review import create_review_agent
from agents.polishing import create_polishing_agent
from state.schema import AgentState
from config import MAX_REVIEW_ITERATIONS


def should_continue_review(state: AgentState) -> str:
    review_result = state.get("review_result") or {}
    if review_result.get("passed", False):
        return "polishing"
    return "writing"


def create_article_workflow():
    workflow = StateGraph(AgentState)

    workflow.add_node("research", create_research_agent())
    workflow.add_node("writing", create_writing_agent())
    workflow.add_node("review", create_review_agent(MAX_REVIEW_ITERATIONS))
    workflow.add_node("polishing", create_polishing_agent())

    workflow.set_entry_point("research")
    workflow.add_edge("research", "writing")
    workflow.add_edge("writing", "review")

    workflow.add_conditional_edges(
        "review",
        should_continue_review,
        {"writing": "writing", "polishing": "polishing"}
    )

    workflow.add_edge("polishing", END)

    return workflow.compile()


_app = create_article_workflow()