from app.ai.client import client
from app.ai.dispatcher import execute_tool
from app.ai.schema import function_to_tool
from app.ai.state import AgentState
from app.ai.tools import TOOLS


class AIService:
    """
    Coordinates communication between the application,
    the LLM, and available tools.
    """

    def execute_tool_call(self, state: AgentState, tool_call) -> None:
        """
        Executes a tool requested by the LLM and stores the result
        in the agent state.

        The method connects the LLM's tool call with the application's
        tool dispatcher. This keeps tool execution separate from the
        LLM communication logic.
        """

        result = execute_tool(
            name=tool_call.name,
            arguments=tool_call.arguments,
        )

        state.add_tool_result(
            call_id=tool_call.call_id,
            result=result,
        )

    def ask(self, message: str) -> str:

        tools = [
            function_to_tool(function) for function in TOOLS.values()
        ]

        response = client.responses.create(
            model="gpt-4.1-mini",
            input=message,
            tools=tools,
        )

        while True:
            tool_outputs = []

            for item in response.output:
                if item.type != "function_call":
                    continue

                result = execute_tool(
                    name=item.name,
                    arguments=item.arguments,
                )

                tool_outputs.append(
                    {
                        "type": "function_call_output",
                        "call_id": item.call_id,
                        "output": str(result),
                    }
                )

            if not tool_outputs:
                return response.output_text

            response = client.responses.create(
                model="gpt-4.1-mini",
                previous_response_id=response.id,
                input=tool_outputs,
                tools=tools,
            )
