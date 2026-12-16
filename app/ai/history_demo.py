from app.ai.memory_service import MemoryService


def main():
    history = MemoryService.get_history_oldest_first(
        "postgres-demo"
    )

    for snapshot in history:
        step = snapshot.metadata["step"]
        messages = snapshot.values.get("messages", [])

        if not messages:
            print(f"STEP {step}: no messages")
            print("-" * 60)
            continue

        last = messages[-1]

        print(
            f"STEP {step}:",
            type(last).__name__,
        )

        print(last.content)
        print("-" * 60)


if __name__ == "__main__":
    main()
