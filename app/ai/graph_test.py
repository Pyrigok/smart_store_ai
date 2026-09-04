from langchain_core.messages import HumanMessage

from app.ai.graph import build_graph

graph = build_graph()

state = {
    "messages": [
        HumanMessage(content="Show me product 2.")
    ]
}

config = {
    "configurable": {
        "thread_id": "vasyl",
        "customer_id": 15,
    }
}

result = graph.invoke(
    state,
    config=config,
)

print("\nFINAL STATE:")
#
# for message in result["messages"]:
#     print(type(message).__name__)
#     print(message)
#     print()
