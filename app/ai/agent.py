from app.ai.client import client
from app.ai.dispatcher import execute_tool
from app.ai.schema import function_to_tool
from app.ai.state import AgentState
from app.ai.tools import TOOLS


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

    def __init__(self):
        """
        Initializes the agent and builds the tool definitions
        that are exposed to the LLM.
        """

        self.tools = [
            function_to_tool(function)
            for function in TOOLS.values()
        ]

    def run(self, message: str) -> AgentState:
        """
        Runs the agent for a single user message.

        The agent repeatedly communicates with the LLM and executes
        requested tools until the LLM produces a final response.

        This implements the core agent loop:

            user
              ↓
            LLM
              ↓
            tool call?
            ↙       ↘
          yes        no
           ↓          ↓
         tool        finish
           ↓
         result
           ↓
          LLM
           ↓
         repeat
        """

        state = AgentState(message)

        response = client.responses.create(
            model="gpt-4.1-mini",
            input=message,
            tools=self.tools,
        )

        while True:

            has_tool_calls = False

            tool_start_index = len(state.messages)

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

            if not has_tool_calls:
                state.add_assistant_message(
                    response.output_text
                )

                return state

            tool_outputs = state.get_tool_outputs_since(
                tool_start_index
            )

            response = client.responses.create(
                model="gpt-4.1-mini",
                previous_response_id=response.id,
                input=tool_outputs,
                tools=self.tools,
            )
