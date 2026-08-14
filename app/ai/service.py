from app.ai.client import client
from app.ai.dispatcher import execute_tool
from app.ai.schema import function_to_tool
from app.ai.tools import TOOLS


class AIService:
    """
    Coordinates communication between the application,
    the LLM, and available tools.
    """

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
