from langchain_core.messages import AIMessage, ToolMessage
from langgraph.types import interrupt

from app.ai.graph_state import GraphState


def approval_node(state: GraphState):
    """
    Pauses graph execution until the customer approves
    or rejects a purchase request.
    """
    last_ai_message = None

    for message in reversed(state["messages"]):
        if isinstance(message, AIMessage):
            last_ai_message = message
            break

    if last_ai_message is None:
        return {}

    purchase_calls = [
        tool_call
        for tool_call in last_ai_message.tool_calls
        if tool_call["name"] == "purchase_product"
    ]

    if not purchase_calls:
        return {}

    # For now, we support one purchase request per AI response.
    tool_call = purchase_calls[0]

    approval = interrupt(
        {
            "type": "purchase_approval",
            "tool_call_id": tool_call["id"],
            "product_id": tool_call["args"]["product_id"],
            "message": (
                f"Підтвердити покупку товару "
                f"№{tool_call['args']['product_id']}?"
            ),
        }
    )

    if approval is True:
        return {
            "purchase_approved": True,
        }

    return {
        "purchase_approved": False,
        "messages": [
            ToolMessage(
                content="Покупку відхилено користувачем.",
                tool_call_id=tool_call["id"],
            )
        ],
    }
