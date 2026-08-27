import json

from app.ai.tools import TOOLS


def execute_tool(name: str, arguments: str):
    """
    Executes a tool requested by the LLM.

    The dispatcher is responsible for locating the tool,
    decoding JSON arguments, invoking the tool, and returning
    either the tool result or an error object.
    """

    tool = TOOLS.get(name)

    if tool is None:
        return {
            "error": f"Unknown tool: {name}"
        }

    try:
        kwargs = json.loads(arguments or "{}")

        # LangChain tool
        if hasattr(tool, "invoke"):
            return tool.invoke(kwargs)

        # Plain Python function
        return tool(**kwargs)

    except Exception as exc:
        return {
            "error": str(exc)
        }
