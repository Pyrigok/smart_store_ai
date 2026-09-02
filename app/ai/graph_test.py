from langchain_core.messages import HumanMessage

from app.ai.graph import build_graph


graph = build_graph()

state = {
    "messages": [
        HumanMessage(
            # content="Who are you?",
            # content="What can you do?",
            # content="Show me product 2."
            content="How many iPhones do you have?"
        )
    ]
}

result = graph.invoke(state)

print("\nFINAL STATE:")

for message in result["messages"]:
    print(type(message).__name__)
    print(message)
    print()
