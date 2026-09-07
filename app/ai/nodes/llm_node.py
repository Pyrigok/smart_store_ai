from langchain_core.messages import SystemMessage
from langchain_core.runnables import RunnableConfig

from app.ai.graph_state import GraphState
from app.ai.langchain_agent import LangChainAgent
from app.ai.prompts import STORE_AGENT_PROMPT
from app.ai.config import get_runtime_config


agent = LangChainAgent()


def llm_node(
    state: GraphState,
    config: RunnableConfig,
):
    print("\nLLM NODE")

    runtime_config = get_runtime_config(config)

    print(
        f"\nLLM NODE | "
        f"Thread: {runtime_config.thread_id} | "
        f"Customer: {runtime_config.customer_id} | "
        f"Language: {runtime_config.language}"
    )

    system_prompt = f"""
    {STORE_AGENT_PROMPT}

    Response language:
    {runtime_config.language}

    Always respond to the user in the specified language.
    Do not switch languages unless the user explicitly asks you to.
    """

    messages = [
        SystemMessage(content=system_prompt),
        *state["messages"],
    ]

    print("\nCONFIG:")
    print(config)

    print("\nConversation history:")

    for index, message in enumerate(messages, start=1):
        print(
            f"{index}. {message.__class__.__name__}: "
            f"{message.content}"
        )

    response = agent.model_with_tools.invoke(messages)

    print("AI tool calls:", response.tool_calls)

    return {
        "messages": [response]
    }
