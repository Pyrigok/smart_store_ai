from langgraph.prebuilt import ToolNode

from app.ai.tools import TOOLS


tool_node = ToolNode(
    list(TOOLS.values()),
    handle_tool_errors=True,
)
