from langchain_core.messages import HumanMessage
from langgraph.types import Command

from app.ai.graph import build_graph

graph = build_graph()

config = {
    "configurable": {
        # "thread_id": "interrupt-demo-v2",
        "thread_id": "interrupt-reject-demo",
        "customer_id": 42,
        "language": "uk",
    }
}

# result = graph.invoke(
#     {
#         "messages": [
#             HumanMessage(content="Купити товар 2.")
#         ]
#     },
#     config=config,
# )
result = graph.invoke(
    Command(resume=False),
    config,
)

print(result)
