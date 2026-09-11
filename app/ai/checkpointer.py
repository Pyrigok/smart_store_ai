from langgraph.checkpoint.postgres import PostgresSaver

from app.settings import settings


def create_checkpointer():
    """
    Creates a PostgreSQL-backed LangGraph checkpointer context manager.
    """
    return PostgresSaver.from_conn_string(settings.postgres_url)
