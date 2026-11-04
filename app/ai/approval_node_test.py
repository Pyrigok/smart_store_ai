from langchain_core.messages import AIMessage

from app.ai.nodes.approval_node import approval_node

state = {
    "messages": [
        AIMessage(
            content="",
            # tool_calls=[
            #     {
            #         "id": "call_123",
            #         "name": "purchase_product",
            #         "args": {
            #             "product_id": 2,
            #         },
            #         "type": "tool_call",
            #     }
            # ],
tool_calls=[
    {
        "id": "call_123",
        "name": "get_product",
        "args": {"product_id": 2},
        "type": "tool_call",
    }
]
        )
    ]
}

result = approval_node(state)

print(result)
