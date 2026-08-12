import json

from app.ai.tools import TOOLS


def execute_tool(name: str, arguments: str):
    tool = TOOLS.get(name)

    if tool is None:
        return {
            "error": f"Unknown tool: {name}"
        }

    try:
        kwargs = json.loads(arguments or "{}")

        result = tool(**kwargs)

        return result

    except Exception as exc:
        return {
            "error": str(exc)
        }
