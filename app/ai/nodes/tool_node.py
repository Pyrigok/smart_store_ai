from app.ai.tools import TOOLS
from langgraph.prebuilt import ToolNode

tool_node = ToolNode(
    list(TOOLS.values()),
    handle_tool_errors=True,
)
