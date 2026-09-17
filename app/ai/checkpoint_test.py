from app.ai.memory_service import MemoryService

THREAD_ID = "postgres-demo"

CHECKPOINT_ID = input("Checkpoint ID: ")

snapshot = MemoryService.get_checkpoint(
    THREAD_ID,
    CHECKPOINT_ID,
)

if snapshot is None:
    print("Checkpoint not found.")
    raise SystemExit()

print("\nSTEP:", snapshot.metadata["step"])
print("NEXT:", snapshot.next)

print("\nMESSAGES:\n")

for i, message in enumerate(snapshot.values["messages"], start=1):
    print(f"{i}. {type(message).__name__}")
    print(message.content)
    print("-" * 40)
