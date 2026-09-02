from app.ai.conversation_service import ConversationService
from app.ai.graph import build_graph

graph = build_graph()
conversation = ConversationService()

# questions = [
#     "Show me product 2.",
#     "What is its stock?",
# ]
#
# questions = [
#     "Show me product 2.",
#     "What is its price after discount?",
# ]

questions = [
    "Show me product 2.",
    "And product 1?",
    "Which one is more expensive?",
]

for question in questions:

    print(f"\nUSER: {question}")

    conversation.add_user_message(question)

    result = graph.invoke(
        conversation.state()
    )

    conversation.update(
        result["messages"]
    )

    print(
        "\nASSISTANT:"
    )

    print(
        result["messages"][-1].content
    )

print("\nCONVERSATION HISTORY:\n")

for message in conversation.messages:
    print(type(message).__name__)
    print(message.content)
    print("-" * 40)