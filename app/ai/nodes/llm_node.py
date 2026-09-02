from langchain_core.messages import SystemMessage

from app.ai.graph_state import GraphState
from app.ai.langchain_agent import LangChainAgent
from app.ai.prompts import STORE_AGENT_PROMPT


agent = LangChainAgent()


def llm_node(state: GraphState):
    """
    Calls the language model using the current conversation state.

    A SystemMessage defining the Smart Store assistant role is
    automatically prepended before the conversation history.

    Returns:
        dict: New AIMessage appended to the graph state.
    """

    print("\nLLM NODE")

    messages = [
        SystemMessage(content=STORE_AGENT_PROMPT),
        *state["messages"],
    ]

    response = agent.model_with_tools.invoke(messages)

    print("AI tool calls:", response.tool_calls)

    return {
        "messages": [response]
    }
