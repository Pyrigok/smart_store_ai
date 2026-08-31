from app.ai.constants import TOOLS_NODE, END_NODE


def should_continue(state):
    """
    Determines the next node in the LangGraph workflow.

    If the last AI message contains tool calls, execution is
    routed to the tools node. Otherwise, the graph finishes.
    """

    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return TOOLS_NODE

    return END_NODE