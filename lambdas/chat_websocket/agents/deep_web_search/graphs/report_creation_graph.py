import json
import uuid
from typing import List, Literal, Optional, Set, TypedDict

from langchain_core.messages.base import BaseMessage
from langchain_core.prompts.chat import ChatPromptTemplate
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from pydantic import BaseModel

from agents.deep_web_search.classes.report_creation_state import ReportCreationState
from agents.deep_web_search.edges.should_continue import should_continue
from agents.deep_web_search.nodes.create_report import create_report
from agents.deep_web_search.nodes.report_creation_tool_node import (
    report_creation_tool_node,
)

workflow = StateGraph(ReportCreationState)
workflow.add_node("agent", create_report)
workflow.add_node("tools", report_creation_tool_node)
workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", should_continue, ["tools", END])
workflow.add_edge("tools", "agent")

report_creation_graph = workflow.compile()
