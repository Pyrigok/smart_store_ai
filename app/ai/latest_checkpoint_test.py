from app.ai.memory_service import MemoryService

snapshot = MemoryService.get_latest_checkpoint("postgres-demo")

print("TYPE:")
print(type(snapshot))

# snapshot.values - our GraphState
print("\nVALUES:")
print(snapshot.values)

print("\nMETADATA:")
print(snapshot.metadata)

print("\nNEXT:")
print(snapshot.next)
