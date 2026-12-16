
from app.ai.async_checkpointer_manager import async_checkpointer_manager
from app.ai.graph_builder import GraphBuilder
from app.ai.nodes.llm_node import llm_node


async def build_async_graph():
    """
    Builds a LangGraph application with an asynchronous
    PostgreSQL checkpointer and asynchronous LLM node.
    """
    checkpointer = await async_checkpointer_manager.get()

    return GraphBuilder(
        checkpointer=checkpointer,
        llm_node=llm_node,
    ).build()
