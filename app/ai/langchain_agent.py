from langchain_core.messages import HumanMessage, ToolMessage
from langchain_openai import ChatOpenAI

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
        Runs the LangChain agent loop.

        The agent repeatedly sends the conversation history
        to the LLM, executes requested tools, appends ToolMessages,
        and continues until the model returns a final answer.
        """

        messages = [
            HumanMessage(content=message)
        ]

        for iteration in range(self.MAX_ITERATIONS):

            print(f"\n--- Iteration {iteration + 1} ---")

            response = self.model_with_tools.invoke(messages)

            messages.append(response)

            if not response.tool_calls:
                return response

            tool_messages = self._execute_tools(
                response.tool_calls
            )

            messages.extend(tool_messages)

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