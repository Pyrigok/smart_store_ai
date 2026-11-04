from langchain_core.messages import HumanMessage

from app.ai.nodes.llm_node import agent


messages = [
    HumanMessage(
        content="Поясни коротко, що таке ноутбук Dell XPS."
    )
]

for index, chunk in enumerate(
    agent.model_with_tools.stream(messages),
    start=1,
):
    print(
        f"Chunk {index}: {chunk.content!r}"
    )

print("\nStreaming finished.")