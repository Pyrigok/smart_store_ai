from langchain_core.messages import SystemMessage
from langchain_core.messages.utils import (
    trim_messages,
    count_tokens_approximately,
)
from langchain_core.runnables import RunnableConfig

from app.ai.config import get_runtime_config
from app.ai.graph_state import GraphState
from app.ai.langchain_agent import LangChainAgent
from app.ai.prompts import STORE_AGENT_PROMPT


agent = LangChainAgent()


async def llm_node(state: GraphState, config: RunnableConfig):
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

    messages = trim_messages(
        state["messages"],
        strategy="last",
        token_counter=count_tokens_approximately,
        max_tokens=2000,
        start_on="human",
        end_on=("human", "tool"),
    )

    messages = [
        SystemMessage(content=system_prompt),
        *messages,
    ]

    print("\nConversation history sent to LLM:")

    for index, message in enumerate(messages, start=1):
        print(
            f"{index}. "
            f"{message.__class__.__name__}: "
            f"{message.content}"
        )
    print("\n History end.")

    response = None

    async for chunk in agent.model_with_tools.astream(messages):
        if response is None:
            response = chunk
        else:
            response += chunk

    print("AI tool calls:", response.tool_calls)

    return {"messages": [response]}
