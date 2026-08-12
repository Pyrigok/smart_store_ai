from app.ai.client import client
from app.ai.tools import get_products, TOOLS

class AIService:

    def ask(self, message: str) -> str:

        tools = [
            {
                "type": "function",
                "name": "get_products",
                "description": "Get the list of all products in the store.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": [],
                },
            }
        ]

        response = client.responses.create(
            model="gpt-4.1-mini",
            input=message,
            tools=tools,
        )

        tool_outputs = []

        for item in response.output:
            if item.type != "function_call":
                continue

            tool = TOOLS[item.name]

            result = tool()

            tool_outputs.append(
                {
                    "type": "function_call_output",
                    "call_id": item.call_id,
                    "output": str(result),
                }
            )

        if tool_outputs:
            response = client.responses.create(
                model="gpt-4.1-mini",
                previous_response_id=response.id,
                input=tool_outputs,
            )

        return response.output_text
