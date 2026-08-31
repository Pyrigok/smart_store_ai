from app.ai.langchain_state import LangChainAgentState
from app.ai.constants import TOOLS_NODE, END_NODE


def should_continue(state: LangChainAgentState) -> str:
    """
    Determines which node should execute next.

    The router inspects the last AIMessage in the conversation.
    If the message contains tool calls, execution should continue
    with the Tools node. Otherwise, the workflow is complete.

    Returns:
        "tools" — execute tools.
        "end" — finish the workflow.
    """

    last_message = state.messages[-1]

    if last_message.tool_calls:
        return TOOLS_NODE

    return END_NODE



