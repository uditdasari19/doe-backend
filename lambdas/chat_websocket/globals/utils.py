from typing import Dict, List, Optional
import uuid
import asyncio


class ResourceUsageTracker:
    def __init__(
        self,
        usage_name: str = "",
        usage_description: str = "",
    ):
        self.id: str = str(uuid.uuid4())
        self.usage_name: str = usage_name
        self.input_tokens: int = 0
        self.output_tokens: int = 0
        self.usage_description: str = usage_description
        self.log_probability: float = 0.0

    @classmethod
    async def create(
        cls,
        usage_name: str = "",
        usage_description: str = "",
    ):
        """Async factory method to create and initialize a ResourceUsageTracker"""
        tracker = cls(usage_name, usage_description)
        await add_resource_usage_tracker(tracker)
        return tracker

    def __str__(self) -> str:
        return (
            f"ResourceUsageTracker:\n"
            f"  ID: {self.id}\n"
            f"  Usage Name: {self.usage_name}\n"
            f"  Input Tokens: {self.input_tokens}\n"
            f"  Output Tokens: {self.output_tokens}\n"
            f"  Log Probability: {self.log_probability}\n"
            f"  Usage Description: {self.usage_description}"
        )


# Global variables
citations: List[str] = []
message_id: Optional[str] = None
connection_id: Optional[str] = None
resource_usage_tracker_list: Dict[str, ResourceUsageTracker] = {}
resource_tracker_lock = asyncio.Lock()  # AsyncIO lock instead of threading.Lock


# Citations related functions
def add_citations(items: List[str]):
    """Function to append items to the citations list."""
    global citations
    citations.extend(items)


def get_citations() -> List[str]:
    """Function to retrieve the current citations list."""
    return citations


def clear_citations():
    """Function to clear all citations from the list.
    Should be called at the start of each lambda invocation to prevent
    citations from previous executions persisting when using CLI tool or running locally.
    """
    global citations
    citations.clear()


# Resource usage tracker related functions
async def add_log_probability(resource_usage_tracker_id: str, log_probability: float):
    global resource_usage_tracker_list
    async with resource_tracker_lock:
        resource_usage_tracker = resource_usage_tracker_list.get(
            resource_usage_tracker_id
        )
        if resource_usage_tracker is None:
            print(f"Warning: No resource usage tracker found for ID: {resource_usage_tracker_id}")
            return
        resource_usage_tracker.log_probability += log_probability
        resource_usage_tracker_list[resource_usage_tracker_id] = resource_usage_tracker


async def add_input_token_usage(resource_usage_tracker_id: str, input_tokens: int):
    global resource_usage_tracker_list
    async with resource_tracker_lock:
        resource_usage_tracker = resource_usage_tracker_list.get(
            resource_usage_tracker_id
        )
        if resource_usage_tracker is None:
            print(f"Warning: No resource usage tracker found for ID: {resource_usage_tracker_id}")
            return None
        resource_usage_tracker.input_tokens += input_tokens
        resource_usage_tracker_list[resource_usage_tracker_id] = resource_usage_tracker
        return resource_usage_tracker


async def add_output_token_usage(resource_usage_tracker_id: str, output_tokens: int):
    global resource_usage_tracker_list
    async with resource_tracker_lock:
        resource_usage_tracker = resource_usage_tracker_list.get(
            resource_usage_tracker_id
        )
        if resource_usage_tracker is None:
            print(f"Warning: No resource usage tracker found for ID: {resource_usage_tracker_id}")
            return None
        resource_usage_tracker.output_tokens += output_tokens
        resource_usage_tracker_list[resource_usage_tracker_id] = resource_usage_tracker
        return resource_usage_tracker


async def get_resource_usage_tracker(
    resource_usage_tracker_id: str,
) -> Optional[ResourceUsageTracker]:
    async with resource_tracker_lock:
        return resource_usage_tracker_list.get(resource_usage_tracker_id, None)


async def add_resource_usage_tracker(resource_usage_tracker: ResourceUsageTracker):
    global resource_usage_tracker_list
    async with resource_tracker_lock:
        resource_usage_tracker_list[resource_usage_tracker.id] = resource_usage_tracker


async def get_resource_usage_tracker_list() -> Dict[str, ResourceUsageTracker]:
    async with resource_tracker_lock:
        return dict(
            resource_usage_tracker_list
        )  # Return a copy to prevent external modifications


async def clear_resource_usage_tracker_list():
    global resource_usage_tracker_list
    async with resource_tracker_lock:
        resource_usage_tracker_list.clear()


# Message ID related functions
def set_message_id(mid: str):
    """Function to set the message_id global variable."""
    global message_id
    message_id = mid


def get_message_id() -> Optional[str]:
    """Function to retrieve the current message_id."""
    return message_id


def clear_message_id():
    """Function to clear the message_id."""
    global message_id
    message_id = None


# Connection ID related functions
def set_connection_id(cid: str):
    """Function to set the connection_id global variable."""
    global connection_id
    connection_id = cid


def get_connection_id() -> Optional[str]:
    """Function to retrieve the current connection_id."""
    return connection_id


def clear_connection_id():
    """Function to clear the connection_id."""
    global connection_id
    connection_id = None
