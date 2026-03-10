from langgraph.prebuilt import ToolNode

from agents.deep_web_search.report_creation_model_with_tools import TOOLS

report_creation_tool_node = ToolNode(TOOLS)
