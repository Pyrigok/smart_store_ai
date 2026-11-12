import asyncio
from uuid import uuid4

from langchain_core.messages import HumanMessage, ToolMessage

from app.ai.async_checkpointer_manager import async_checkpointer_manager
from app.ai.async_graph import build_async_graph
from langgraph.types import Command


async def main():
    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id,
            "customer_id": 42,
            "language": "uk",
        }
    }

    try:
        graph = await build_async_graph()

        print("TEST THREAD ID:", thread_id)

        # --------------------------------------------------
        # 1. INITIAL GRAPH EXECUTION
        # --------------------------------------------------

        print("\n========== INITIAL GRAPH EXECUTION ==========")

        async for mode, event in graph.astream(
            {
                "messages": [
                    HumanMessage(content="Купи товар з ID 2.")
                ]
            },
            config=config,
            stream_mode=["messages", "tasks"],
        ):
            print(f"\nSTREAM MODE: {mode}")

            if mode == "messages":
                message_chunk, metadata = event

                print("MESSAGE CHUNK:", message_chunk)
                print("METADATA:", metadata)

            elif mode == "tasks":
                print("TASK EVENT:", event)

        # --------------------------------------------------
        # 2. CHECKPOINT AFTER INTERRUPT
        # --------------------------------------------------

        state = await graph.aget_state(config)

        print("\n========== CHECKPOINT AFTER INITIAL EXECUTION ==========")
        print("NEXT NODES:", state.next)

        for task in state.tasks:
            print("TASK INTERRUPTS:", task.interrupts)

        # --------------------------------------------------
        # 3. GRAPH RESUME
        # --------------------------------------------------

        if state.next:
            print("\n========== GRAPH RESUME ==========")

            async for mode, event in graph.astream(
                Command(resume=True),
                config=config,
                stream_mode=["messages", "tasks"],
            ):
                print(f"\nSTREAM MODE: {mode}")

                if mode == "messages":
                    message_chunk, metadata = event

                    print("MESSAGE CHUNK:", message_chunk)
                    print("METADATA:", metadata)

                elif mode == "tasks":
                    print("TASK EVENT:", event)

                    if event.get("name") == "tools" and "result" in event:
                        for message in event["result"].get("messages", []):
                            if isinstance(message, ToolMessage):
                                print("\nTOOL RESULT:")
                                print("Name:", message.name)
                                print("Tool call ID:", message.tool_call_id)
                                print("Content:", message.content)

        # --------------------------------------------------
        # 4. FINAL CHECKPOINT
        # --------------------------------------------------

        state = await graph.aget_state(config)

        print("\n========== FINAL CHECKPOINT ==========")
        print("NEXT NODES:", state.next)

    finally:
        await async_checkpointer_manager.close()


if __name__ == "__main__":
    asyncio.run(main())
