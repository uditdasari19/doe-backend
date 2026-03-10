import uuid
from llm_config import get_llm

from tools.response_aggregator.response_aggregator import response_aggregator

TOOLS = [
    response_aggregator,
]


async def report_creation_model_with_tools(resource_usage_tracker_id: str):
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)

    return llm.bind_tools(TOOLS)
