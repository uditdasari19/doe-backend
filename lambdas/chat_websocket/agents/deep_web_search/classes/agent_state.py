from typing import Annotated, List, Set, TypedDict
from langchain_core.messages.base import BaseMessage


def add_messages(
    old_messages: List[BaseMessage], new_messages: List[BaseMessage]
) -> List[BaseMessage]:
    return old_messages + new_messages


class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    user_query: str
    current_depth: int
    max_depth_explored_till_now: int
    sublinks_at_depth: List[Set[str]]
    max_depth_that_can_be_explored: int
    min_depth_that_should_be_explored: int
    current_total_links_explored: int
    min_total_links: int
    explored_urls: Set[str]
    explored_topics: List[str]
    max_links_that_can_be_explored: int
    user_id: str
