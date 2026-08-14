import inspect


def function_to_tool(function):
    """
    Converts a Python function into a tool schema that
    can be provided to the LLM.
    """

    signature = inspect.signature(function)

    properties = {}
    required = []

    for name, parameter in signature.parameters.items():

        if parameter.annotation is int:
            properties[name] = {
                "type": "integer",
            }

        elif parameter.annotation is str:
            properties[name] = {
                "type": "string",
            }

        elif parameter.annotation is float:
            properties[name] = {
                "type": "number",
            }

        if parameter.default is inspect.Parameter.empty:
            required.append(name)

    return {
        "type": "function",
        "name": function.__name__,
        "description": function.__doc__ or "",
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": required,
        },
    }
