from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage, ToolMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from app.ai.constants import END_NODE, TOOLS_NODE
from app.ai.langchain_agent import LangChainAgent
from app.ai.router import should_continue
from app.ai.tools import TOOLS


class GraphState(TypedDict):
    """
    Defines the shared state of the LangGraph workflow.

    The messages field stores the complete conversation history.
    New messages are automatically appended using LangGraph's
    built-in message reducer.
    """

    messages: Annotated[list[BaseMessage], add_messages]


agent = LangChainAgent()
tool_node = ToolNode(list(TOOLS.values()))


def llm_node(state: GraphState):
    """
    Calls the language model using the current conversation state.

    The returned AI message is added to the LangGraph state.
    """

    print("\nLLM NODE")

    response = agent.model_with_tools.invoke(
        state["messages"]
    )

    print("AI tool calls:", response.tool_calls)

    return {
        "messages": [response]
    }


def old_tools_node(state: GraphState):
    """
    Executes all tool calls requested by the language model.

    Each tool result is converted into a ToolMessage and returned
    to the LangGraph state.
    """

    last_message = state["messages"][-1]

    tool_messages = []

    print("\nTOOLS NODE")

    for tool_call in last_message.tool_calls:
        print(
            f"Executing: {tool_call['name']} "
            f"{tool_call['args']}"
        )

        tool = TOOLS[tool_call["name"]]

        result = tool.invoke(
            tool_call["args"]
        )

        print("Result:", result)

        tool_messages.append(
            ToolMessage(
                content=str(result),
                tool_call_id=tool_call["id"],
            )
        )

    return {
        "messages": tool_messages
    }


def build_graph():
    """
    Creates and compiles the LangGraph workflow.

    The workflow routes execution between the LLM and tools
    until the router determines that a final answer is ready.
    """

    workflow = StateGraph(GraphState)

    workflow.add_node("llm", llm_node)
    workflow.add_node(TOOLS_NODE, tool_node)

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
