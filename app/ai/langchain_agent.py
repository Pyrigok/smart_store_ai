from langchain_core.messages import ToolMessage, AIMessage
from langchain_openai import ChatOpenAI

from app.ai.constants import END_NODE, TOOLS_NODE
from app.ai.langchain_state import LangChainAgentState
from app.ai.router import should_continue
from app.settings import settings
from app.ai.tools import TOOLS


class LangChainAgent:
    """
    AI agent built with LangChain primitives while keeping
    our own execution loop.

    A manual implementation of a LangChain-powered agent.
    This class demonstrates how modern AI agents work
    internally before introducing LangGraph.

    Responsibilities:
    - maintain conversation state
    - call the language model
    - execute tool calls
    - route execution between nodes
    - stop when a final answer is produced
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

    def _call_llm(self, state: LangChainAgentState) -> AIMessage:
        """
        Sends the current conversation state to the language model.

        The model receives the full conversation history and returns
        an AIMessage, which is appended to the conversation state.

        Returns:
            AIMessage: The model response containing either tool calls
            or a final answer.
        """

        print("\nLLM NODE")

        response = self.model_with_tools.invoke(state.messages)

        print("AI tool calls:", response.tool_calls)

        state.add_ai_message(response)

        return response

    def run(self, message: str) -> LangChainAgentState:
        """
        Executes the agent workflow from start to finish.

        Workflow:
            START
              ↓
            LLM Node
              ↓
            Router
              ├── TOOLS_NODE → back to LLM Node
              └── END_NODE → return state

        Returns:
            LangChainAgentState: Final conversation state containing
            the full message history.
        """

        state = LangChainAgentState()

        state.add_user_message(message)

        for iteration in range(self.MAX_ITERATIONS):

            print(f"\n--- Iteration {iteration + 1} ---")

            self._call_llm(state)

            next_node = should_continue(state)
            print(f"ROUTER → {next_node}")

            if next_node == TOOLS_NODE:
                self._tools_node(state)
                continue

            if next_node == END_NODE:
                return state

            raise RuntimeError(f"Unknown next node: {next_node}")

        raise RuntimeError(
            "Maximum number of iterations exceeded."
        )

    def _tools_node(self, state: LangChainAgentState):
        """
        Executes all tool calls requested by the latest AIMessage.

        The node reads tool calls from the conversation state,
        executes each tool, creates ToolMessages, and appends
        them back into the conversation history.
        """

        last_ai_message = state.messages[-1]
        tool_messages = []

        print("\nTOOLS NODE")

        for tool_call in last_ai_message.tool_calls:
            print(
                f"Executing: {tool_call['name']} "
                f"{tool_call['args']}"
            )

            tool = TOOLS[tool_call["name"]]

            result = tool.invoke(tool_call["args"])

            print("Result:", result)

            tool_messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call["id"],
                )
            )

        state.add_tool_messages(tool_messages)
