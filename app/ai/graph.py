from app.ai.checkpointer_manager import checkpointer_manager
from app.ai.graph_builder import GraphBuilder


_graph = GraphBuilder(
    checkpointer=checkpointer_manager.get()
).build()


def build_graph():
    """Returns the shared compiled AI agent graph."""
    return _graph
