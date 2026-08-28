from langchain_core.messages import HumanMessage, ToolMessage
from langchain_openai import ChatOpenAI

from app.ai.langchain_state import LangChainAgentState
from app.settings import settings
from app.ai.tools import TOOLS


class LangChainAgent:
    """
    AI agent built with LangChain primitives while keeping
    our own execution loop.

    This class demonstrates how LangChain tools and messages
    work internally before introducing LangGraph.
    """

    MAX_ITERATIONS = 10

    def __init__(self):
        """
        Initializes the language model and binds all available tools.
        """

        self.model = ChatOpenAI(
            model="gpt-4.1-mini",
            api_key=settings.OPENAI_API_KEY,
        )

        self.model_with_tools = self.model.bind_tools(
            list(TOOLS.values())
        )

    def run(self, message: str):
        """
        Runs the LangChain agent loop until a final answer is produced.
        """

        state = LangChainAgentState()

        state.add_user_message(message)

        for iteration in range(self.MAX_ITERATIONS):

            print(f"\n--- Iteration {iteration + 1} ---")

            response = self.model_with_tools.invoke(
                state.messages
            )

            state.add_ai_message(response)

            if not response.tool_calls:
                return state

            tool_messages = self._execute_tools(
                response.tool_calls
            )

            state.add_tool_messages(tool_messages)

        raise RuntimeError(
            "Maximum number of iterations exceeded."
        )

    def _execute_tools(self, tool_calls):
        """
        Executes every tool requested by the LLM and converts
        the results into ToolMessage objects.

        Returns a list of ToolMessages that can be appended
        to the conversation history.
        """

        tool_messages = []

        for tool_call in tool_calls:
            tool = TOOLS[tool_call["name"]]

            result = tool.invoke(tool_call["args"])

            tool_messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call["id"],
                )
            )

        return tool_messages