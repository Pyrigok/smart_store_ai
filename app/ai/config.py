from langchain_core.runnables import RunnableConfig
from pydantic import BaseModel


class AgentRuntimeConfig(BaseModel):
    """
    Runtime configuration passed to every graph execution.

    This configuration is not part of the conversation history.
    It contains execution-specific information such as the current
    customer, language and conversation identifier.
    """

    thread_id: str = "default"
    customer_id: int | None = None
    language: str = "uk"


def get_runtime_config(config: RunnableConfig) -> AgentRuntimeConfig:
    """
    Converts LangGraph RunnableConfig into a typed configuration object.
    """

    configurable = config.get("configurable", {})

    return AgentRuntimeConfig(
        thread_id=configurable.get("thread_id", "default"),
        customer_id=configurable.get("customer_id"),
        language=configurable.get("language", "uk"),
    )
