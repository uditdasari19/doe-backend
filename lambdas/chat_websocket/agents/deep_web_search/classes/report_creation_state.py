from typing import Annotated, List, Set, TypedDict
from langchain_core.messages.base import BaseMessage

from agents.deep_web_search.classes.agent_state import add_messages


class ReportCreationState(TypedDict):
    user_query: str
    messages: Annotated[List[BaseMessage], add_messages]
    report: str
    explored_topics: List[str]
    topics_to_be_explored: List[str]
    user_id: str
    citations: List[str]
    raw_report_info: str
    more_topics_that_can_be_explored: int
