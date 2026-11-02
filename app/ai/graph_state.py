from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage, AnyMessage
from langgraph.graph.message import add_messages


class GraphState(TypedDict, total=False):
    """
    Shared state for the Smart Store AI graph.
    """

    messages: Annotated[list[AnyMessage], add_messages]

    pending_purchase: dict

    purchase_approved: bool | None
