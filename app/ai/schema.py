import inspect


def function_to_tool(function):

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
