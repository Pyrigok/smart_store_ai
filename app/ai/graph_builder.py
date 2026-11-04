from langchain_core.messages import AIMessage
from langgraph.graph import START, END, StateGraph

# from app.ai.checkpointer_manager import checkpointer_manager
from app.ai.constants import TOOLS_NODE
from app.ai.graph_state import GraphState
from app.ai.nodes.llm_node import llm_node
from app.ai.nodes.tool_node import tool_node
from app.ai.nodes.approval_node import approval_node


def route_after_llm(state: GraphState):
    """
    Routes execution based on the tool calls requested by the LLM.
    Purchase requests require approval before tool execution.
    """
    for message in reversed(state["messages"]):
        if isinstance(message, AIMessage):
            if not message.tool_calls:
                return END

            if any(
                tool_call["name"] == "purchase_product"
                for tool_call in message.tool_calls
            ):
                return "approval"

            return TOOLS_NODE

    return END


def route_after_approval(state: GraphState):
    """
    Routes execution according to the customer's approval decision.
    """
    if state.get("purchase_approved") is True:
        return TOOLS_NODE

    return "llm"


class GraphBuilder:
    """
    Builds and compiles the LangGraph workflow used by the AI agent.
    The builder is responsible only for constructing the graph:
    registering nodes, defining edges, configuring routing,
    and compiling the final executable graph.
    It does not execute the agent and does not contain business logic.
    """
    #
    # def __init__(self):
    #     """
    #     Initializes a new LangGraph workflow.
    #     """
    #     self.workflow = StateGraph(GraphState)
    #
    #     # Stores conversation history between graph executions.
    #     self.checkpointer = checkpointer_manager.get()

    def __init__(self, checkpointer):
        """
        Initializes a new LangGraph workflow.
        """
        self.workflow = StateGraph(GraphState)
        self.checkpointer = checkpointer

    def add_nodes(self):
        """
        Registers all nodes used by the agent workflow.
        """
        self.workflow.add_node("llm", llm_node)
        self.workflow.add_node(TOOLS_NODE, tool_node)
        self.workflow.add_node("approval", approval_node)

    def add_edges(self):
        """
        Defines how execution moves between graph nodes.
        """
        self.workflow.add_edge(START, "llm")

        # After executing tools, return to the LLM.
        self.workflow.add_edge(TOOLS_NODE, "llm")

        # The LLM decides whether approval is required.
        self.workflow.add_conditional_edges(
            "llm",
            route_after_llm,
            {
                "approval": "approval",
                TOOLS_NODE: TOOLS_NODE,
                END: END,
            },
        )

        # Execute the purchase tool only after approval.
        self.workflow.add_conditional_edges(
            "approval",
            route_after_approval,
            {
                TOOLS_NODE: TOOLS_NODE,
                "llm": "llm",
            },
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