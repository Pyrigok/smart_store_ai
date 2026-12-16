from app.ai.memory_service import MemoryService


def main():
    thread_id = "postgres-demo"
    checkpoint_id = input("Checkpoint ID: ")

    snapshot = MemoryService.get_checkpoint(
        thread_id,
        checkpoint_id,
    )

    if snapshot is None:
        print("Checkpoint not found.")
        return

    print("\nSTEP:", snapshot.metadata["step"])
    print("NEXT:", snapshot.next)

    print("\nMESSAGES:\n")

    for i, message in enumerate(snapshot.values["messages"], start=1):
        print(f"{i}. {type(message).__name__}")
        print(message.content)
        print("-" * 40)


if __name__ == "__main__":
    main()
