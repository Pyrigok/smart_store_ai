import asyncio
from uuid import uuid4

from langchain_core.messages import AIMessageChunk, HumanMessage

from app.ai.async_checkpointer_manager import async_checkpointer_manager
from app.ai.async_graph import build_async_graph


async def main():
    try:
        graph = await build_async_graph()

        config = {
            "configurable": {
                "thread_id": str(uuid4()),
                "customer_id": 42,
                "language": "uk",
            }
        }

        print("TEST THREAD ID:", config["configurable"]["thread_id"])

        state = await graph.aget_state(config)

        print("INITIAL CHECKPOINT:", state.values)

        async for message_chunk, metadata in graph.astream(
            {
                "messages": [
                    HumanMessage(
                        content="Знайди товар з ID 2 і повідом його ціну."
                    )
                ]
            },
            config=config,
            stream_mode="messages",
        ):
            node = metadata.get("langgraph_node")

            if message_chunk.content:
                print(
                    f"Node: {node} | "
                    f"Content: {message_chunk.content!r}"
                )

            if isinstance(message_chunk, AIMessageChunk):
                print(f"\nAIMessageChunk: {message_chunk!r}")
                print(f"Tool call chunks: {message_chunk.tool_call_chunks}")
                print(f"Tool calls: {message_chunk.tool_calls}")

            elif message_chunk.type == "tool":
                print(f"\nToolMessage: {message_chunk.content}")

    finally:
        await async_checkpointer_manager.close()


if __name__ == "__main__":
    asyncio.run(main())