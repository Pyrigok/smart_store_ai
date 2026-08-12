from app.ai.client import client
from app.ai.dispatcher import execute_tool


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
            },
            {
                "type": "function",
                "name": "get_product",
                "description": "Get a product by its ID.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "product_id": {
                            "type": "integer",
                            "description": "The ID of the product.",
                        }
                    },
                    "required": ["product_id"],
                },
            },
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
