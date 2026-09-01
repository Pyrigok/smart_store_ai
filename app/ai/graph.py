from langgraph.graph import START, StateGraph
from langgraph.prebuilt import tools_condition

from app.ai.constants import TOOLS_NODE
from app.ai.graph_state import GraphState
from app.ai.nodes.llm_node import llm_node
from app.ai.nodes.tool_node import tool_node


def build_graph():
    """
    Creates and compiles the LangGraph workflow.
    """

    workflow = StateGraph(GraphState)

    workflow.add_node("llm", llm_node)
    workflow.add_node(TOOLS_NODE, tool_node)

    workflow.add_edge(START, "llm")
    workflow.add_edge(TOOLS_NODE, "llm")

    workflow.add_conditional_edges(
        "llm",
        tools_condition
    )

    return workflow.compile()
