from app.ai.memory_service import MemoryService

history = MemoryService.get_history_oldest_first(
    "postgres-demo"
)

for snapshot in history:

    step = snapshot.metadata["step"]

    messages = snapshot.values["messages"]

    last = messages[-1]

    print(
        f"STEP {step}:",
        type(last).__name__,
    )

    print(last.content)

    print("-" * 60)