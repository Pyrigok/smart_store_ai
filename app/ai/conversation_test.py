from langchain_core.messages import HumanMessage

from app.ai.graph import build_graph

graph = build_graph()

config = {
    "configurable": {
        "thread_id": "vasyl"
    }
}

questions = [
    "Show me product 2.",
    "What is its stock?",
    "What is its discounted price?"
]

for question in questions:

    print(f"\nUSER: {question}")

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(content=question)
            ]
        },
        config=config,
    )

    print("\nASSISTANT:")
    print(result["messages"][-1].content)
