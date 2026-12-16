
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


def _prepare_messages(state: GraphState, config: RunnableConfig):
    """
    Builds the message list sent to the language model.

    Adds the system prompt with the customer's preferred language
    and trims the conversation history to fit the token limit.
    """
    runtime_config = get_runtime_config(config)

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

    return [
        SystemMessage(content=system_prompt),
        *messages,
    ]


def sync_llm_node(state: GraphState, config: RunnableConfig):
    """
    Executes the LLM node synchronously.

    Used by the synchronous graph and invokes the model with
    the standard synchronous invoke() method.
    """
    print("\nLLM NODE (SYNC)")

    runtime_config = get_runtime_config(config)

    print(
        f"\nLLM NODE | "
        f"Thread: {runtime_config.thread_id} | "
        f"Customer: {runtime_config.customer_id} | "
        f"Language: {runtime_config.language}"
    )

    messages = _prepare_messages(state, config)

    response = agent.model_with_tools.invoke(messages)

    print("AI tool calls:", response.tool_calls)

    return {"messages": [response]}


async def llm_node(state: GraphState, config: RunnableConfig):
    """
    Executes the LLM node asynchronously.

    Used by the asynchronous graph and invokes the model through
    astream(), allowing the graph to stream model output.
    """
    print("\nLLM NODE (ASYNC)")

    runtime_config = get_runtime_config(config)

    print(
        f"\nLLM NODE | "
        f"Thread: {runtime_config.thread_id} | "
        f"Customer: {runtime_config.customer_id} | "
        f"Language: {runtime_config.language}"
    )

    messages = _prepare_messages(state, config)

    response = None

    async for chunk in agent.model_with_tools.astream(messages):
        if response is None:
            response = chunk
        else:
            response += chunk

    print("AI tool calls:", response.tool_calls)

    return {"messages": [response]}
