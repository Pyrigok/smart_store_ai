from app.ai.async_checkpointer_manager import async_checkpointer_manager
from app.ai.graph_builder import GraphBuilder


async def build_async_graph():
    """
    Builds a LangGraph application with an asynchronous PostgreSQL checkpointer.
    """
    checkpointer = await async_checkpointer_manager.get()

    return GraphBuilder(
        checkpointer=checkpointer
    ).build()
