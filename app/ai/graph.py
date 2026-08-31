from typing import TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph import StateGraph, START, END

from app.ai.constants import END_NODE, TOOLS_NODE
from app.ai.langchain_agent import LangChainAgent
from app.ai.langchain_state import LangChainAgentState
from app.ai.router import should_continue


class GraphState(TypedDict):
    """
    Defines the state used by the LangGraph workflow.

    The state contains the complete conversation history
    shared between the LLM and tool nodes.
    """

    messages: list[BaseMessage]


agent = LangChainAgent()


def llm_node(state: GraphState):
    """
    Calls the language model using the current graph state.
    """

    agent_state = LangChainAgentState()
    agent_state.messages = state["messages"]

    agent._call_llm(agent_state)

    return {
        "messages": agent_state.messages
    }


def tools_node(state: GraphState):
    """
    Executes tool calls using the current graph state.
    """

    agent_state = LangChainAgentState()
    agent_state.messages = state["messages"]

    agent._tools_node(agent_state)

    return {
        "messages": agent_state.messages
    }


def build_graph():
    """
    Creates and compiles the LangGraph workflow for the AI agent.
    """

    workflow = StateGraph(GraphState)

    workflow.add_node("llm", llm_node)
    workflow.add_node(TOOLS_NODE, tools_node)

    workflow.add_edge(START, "llm")
    workflow.add_edge(TOOLS_NODE, "llm")

    workflow.add_conditional_edges(
        "llm",
        should_continue,
        {
            TOOLS_NODE: TOOLS_NODE,
            END_NODE: END,
        },
    )

    return workflow.compile()
