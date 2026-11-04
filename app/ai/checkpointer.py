from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from app.settings import settings


def create_checkpointer():
    """
    Creates a PostgreSQL-backed LangGraph checkpointer context manager.
    """
    return PostgresSaver.from_conn_string(settings.postgres_url)


def create_async_checkpointer():
    """
    Creates an asynchronous PostgreSQL-backed LangGraph checkpointer
    context manager.
    """
    return AsyncPostgresSaver.from_conn_string(settings.postgres_url)
