from app.ai.memory_service import MemoryService

thread_id = "postgres-demo"

print("Messages:", MemoryService.messages_count(thread_id))

print("\nMetadata:")
print(MemoryService.get_metadata(thread_id))

print("\nLast message:")
print(MemoryService.get_messages(thread_id)[-1].content)
