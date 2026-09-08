from app.ai.graph_builder import GraphBuilder


_graph = GraphBuilder().build()


def build_graph():
    """
    Returns the shared compiled AI agent graph.
    """

    return _graph
