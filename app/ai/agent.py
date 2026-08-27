from app.ai.client import client
from app.ai.dispatcher import execute_tool
from app.ai.state import AgentState
from app.ai.tools import TOOLS
from app.ai.schema import langchain_tool_to_openai_schema


class Agent:
    """
    Coordinates the complete lifecycle of an AI agent.

    The Agent is responsible for communicating with the LLM,
    detecting tool calls, executing tools through the dispatcher,
    storing the interaction in AgentState, and sending tool
    results back to the LLM until a final answer is produced.

    This class represents our own implementation of an AI agent
    before introducing higher-level frameworks such as LangChain
    and LangGraph.
    """
    MAX_ITERATIONS = 10

    def __init__(self):
        """
        Initializes the agent and builds the tool definitions
        that are exposed to the LLM.
        """

        # self.tools = [
        #     function_to_tool(function)
        #     for function in TOOLS.values()
        # ]

        # self.tools = [
        #     tool.tool_schema
        #     for tool in TOOLS.values()
        # ]

        self.tools = [
            langchain_tool_to_openai_schema(tool)
            for tool in TOOLS.values()
        ]

    def run(self, message: str) -> AgentState:
        """
        Runs the complete agent loop.

        The agent communicates with the LLM, executes requested tools,
        sends tool results back to the LLM, and repeats the process
        until a final answer is produced or the iteration limit is
        reached.
        """

        state = AgentState(message)

        response = self._call_llm(message)

        for _ in range(self.MAX_ITERATIONS):

            tool_start_index = len(state.messages)

            has_tool_calls = self._execute_tool_calls(
                response=response,
                state=state,
            )

            if not has_tool_calls:
                state.add_assistant_message(
                    response.output_text
                )

                return state

            tool_outputs = self._build_tool_outputs(
                state=state,
                start_index=tool_start_index,
            )

            response = self._call_llm(
                message=tool_outputs,
                previous_response_id=response.id,
            )

        raise RuntimeError(
            "Agent exceeded the maximum number of iterations."
        )

    def _call_llm(
            self,
            message,
            previous_response_id=None,
    ):
        """
        Sends a request to the LLM.

        When previous_response_id is provided, the request continues
        an existing conversation with the LLM and supplies the new
        tool results.
        """

        kwargs = {
            "model": "gpt-4.1-mini",
            "tools": self.tools,
        }

        if previous_response_id is None:
            kwargs["input"] = message
        else:
            kwargs["previous_response_id"] = previous_response_id
            kwargs["input"] = message

        return client.responses.create(**kwargs)

    def _execute_tool_calls(
            self,
            response,
            state,
    ):
        """
        Executes all tool calls returned by the LLM.

        Each tool call is recorded in AgentState, executed through
        the dispatcher, and followed by storing its result in state.

        Returns True when at least one tool call was executed.
        """

        has_tool_calls = False

        for item in response.output:
            if item.type != "function_call":
                continue

            has_tool_calls = True

            state.add_openai_tool_call(item)

            result = execute_tool(
                name=item.name,
                arguments=item.arguments,
            )

            state.add_tool_result(
                call_id=item.call_id,
                result=result,
            )

        return has_tool_calls

    def _build_tool_outputs(
            self,
            state,
            start_index,
    ):
        """
        Builds the tool output payload that will be sent back
        to the LLM for the current agent iteration.
        """

        return state.get_tool_outputs_since(
            start_index
        )
