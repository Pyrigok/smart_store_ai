import inspect
from langchain_core.tools import StructuredTool

PYTHON_TO_JSON_TYPES = {
    int: "integer",
    float: "number",
    str: "string",
    bool: "boolean",
}


def function_to_tool(function):
    if isinstance(function, StructuredTool):
        return {
            "type": "function",
            "function": {
                "name": function.name,
                "description": function.description,
                "parameters": function.args_schema.model_json_schema(),
            },
        }

    signature = inspect.signature(function)

    properties = {}
    required = []

    for name, parameter in signature.parameters.items():
        annotation = parameter.annotation

        properties[name] = {
            "type": PYTHON_TO_JSON_TYPES.get(annotation, "string")
        }

        if parameter.default is inspect.Parameter.empty:
            required.append(name)

    return {
        "type": "function",
        "function": {
            "name": function.__name__,
            "description": function.__doc__ or "",
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        },
    }

def langchain_tool_to_openai_schema(tool):
    """
    Converts a LangChain tool into the tool schema
    expected by the OpenAI Responses API.

    This adapter allows us to use LangChain tools
    while keeping our custom Agent and OpenAI integration.
    """

    return {
        "type": "function",
        "name": tool.name,
        "description": tool.description,
        "parameters": tool.args_schema.model_json_schema(),
    }
