from langgraph.graph import START, StateGraph
from langgraph.prebuilt import tools_condition

from app.ai.checkpointer_manager import checkpointer_manager

from app.ai.constants import TOOLS_NODE
from app.ai.graph_state import GraphState
from app.ai.nodes.llm_node import llm_node
from app.ai.nodes.tool_node import tool_node


class GraphBuilder:
    """
    Builds and compiles the LangGraph workflow used by the AI agent.

    The builder is responsible only for constructing the graph:
    registering nodes, defining edges, configuring routing,
    and compiling the final executable graph.

    It does not execute the agent and does not contain business logic.
    """

    def __init__(self):
        """
        Initializes a new LangGraph workflow.
        """

        self.workflow = StateGraph(GraphState)

        # Stores conversation history between graph executions.
        self.checkpointer = checkpointer_manager.get()

    def add_nodes(self):
        """
        Registers all nodes used by the agent workflow.
        """

        self.workflow.add_node(
            "llm",
            llm_node,
        )

        self.workflow.add_node(
            TOOLS_NODE,
            tool_node,
        )

    def add_edges(self):
        """
        Defines how execution moves between graph nodes.
        """

        self.workflow.add_edge(
            START,
            "llm",
        )

        self.workflow.add_edge(
            TOOLS_NODE,
            "llm",
        )

        self.workflow.add_conditional_edges(
            "llm",
            tools_condition,
        )

    def build(self):
        """
        Builds and compiles the complete LangGraph workflow.

        Returns:
            CompiledStateGraph:
                Executable LangGraph application.
        """

        self.add_nodes()
        self.add_edges()

        return self.workflow.compile(checkpointer=self.checkpointer)
