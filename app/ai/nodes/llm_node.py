from app.ai.langchain_agent import LangChainAgent
from app.ai.graph_state import GraphState


agent = LangChainAgent()


def llm_node(state: GraphState):
    """
    Calls the language model with the current conversation state.

    Returns:
        dict: New AIMessage that LangGraph appends to the state.
    """

    print("\nLLM NODE")

    response = agent.model_with_tools.invoke(
        state["messages"]
    )

    print("AI tool calls:", response.tool_calls)

    return {
        "messages": [response]
    }
