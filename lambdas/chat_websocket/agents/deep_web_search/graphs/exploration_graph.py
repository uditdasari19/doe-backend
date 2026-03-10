import json
import uuid
from typing import List, Literal, Optional, Set, TypedDict

from langchain_core.messages.base import BaseMessage
from langchain_core.prompts.chat import ChatPromptTemplate
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from pydantic import BaseModel

from agents.deep_web_search.classes.agent_state import AgentState
from agents.deep_web_search.edges.should_continue import should_continue
from agents.deep_web_search.nodes.call_model import call_model
from agents.deep_web_search.nodes.tool_node import tool_node

workflow = StateGraph(AgentState)
workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node)
workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", should_continue, ["tools", END])
workflow.add_edge("tools", "agent")

exploration_graph = workflow.compile()
