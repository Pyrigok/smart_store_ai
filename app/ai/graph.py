
from app.ai.checkpointer_manager import checkpointer_manager
from app.ai.graph_builder import GraphBuilder
from app.ai.nodes.llm_node import sync_llm_node


_graph = GraphBuilder(
    checkpointer=checkpointer_manager.get(),
    llm_node=sync_llm_node,
).build()


def build_graph():
    """Returns the shared compiled synchronous AI agent graph."""
    return _graph
