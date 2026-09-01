from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class GraphState(TypedDict):
    """
    Shared state used by the LangGraph workflow.

    The state stores the entire conversation history.
    LangGraph automatically appends new messages
    using the add_messages reducer.
    """

    messages: Annotated[
        list[BaseMessage],
        add_messages,
    ]
