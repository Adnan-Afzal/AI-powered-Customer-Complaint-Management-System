"""
Builds and compiles the LangGraph pipeline:

    extract_fields -> classify_site_block -> synthesize_defect_summary -> assess_risk -> END

Each step is a separate, independently testable node. The graph is compiled
once at import time and reused across requests (compiling is the relatively
expensive part; invoking is cheap).
"""

from langgraph.graph import END, StateGraph

from app.agents.nodes import (
    assess_risk,
    classify_site_block,
    extract_fields,
    synthesize_defect_summary,
)
from app.agents.state import ComplaintAgentState


def build_graph():
    graph = StateGraph(ComplaintAgentState)

    graph.add_node("extract_fields", extract_fields)
    graph.add_node("classify_site_block", classify_site_block)
    graph.add_node("synthesize_defect_summary", synthesize_defect_summary)
    graph.add_node("assess_risk", assess_risk)

    graph.set_entry_point("extract_fields")
    graph.add_edge("extract_fields", "classify_site_block")
    graph.add_edge("classify_site_block", "synthesize_defect_summary")
    graph.add_edge("synthesize_defect_summary", "assess_risk")
    graph.add_edge("assess_risk", END)

    return graph.compile()


# Compiled once, reused for every request.
complaint_graph = build_graph()


def run_complaint_pipeline(raw_text: str) -> ComplaintAgentState:
    """Entry point used by the API layer."""
    initial_state: ComplaintAgentState = {"raw_text": raw_text, "warnings": []}
    final_state = complaint_graph.invoke(initial_state)
    return final_state
