from globals.utils import ResourceUsageTracker, TokenUsage
from llm_config import get_llm
from data_classes.agents import Agent

from tools.long_term_memory.bundled_tools import TOOLS as LONG_TERM_MEMORY_TOOLS
from tools.document_memory.bundled_tools import TOOLS as DOCUMENT_MEMORY_TOOLS
from tools.archival_memory.bundled_tools import TOOLS as ARCHIVAL_MEMORY_TOOLS

from agents.prompts.descriptions.memory_agent import PROMPT as AGENT_DESCRIPTION
from agents.prompts.instructions.memory_agent import PROMPT as AGENT_INSTRUCTIONS

AGENT_NAME = "MemoryAgent"

TOOLS = LONG_TERM_MEMORY_TOOLS + DOCUMENT_MEMORY_TOOLS + ARCHIVAL_MEMORY_TOOLS

# Initialize these as None, they will be set up asynchronously
memory_agent = None


async def setup_memory_agent():
    memory_agent_resource_usage_tracker = await ResourceUsageTracker.create(
        usage_name="Memory Agent",
        usage_description="Resource usage related to memory agent",
    )
    llm = get_llm(resource_usage_tracker_id=memory_agent_resource_usage_tracker.id)
    return Agent(llm, AGENT_NAME, AGENT_DESCRIPTION, AGENT_INSTRUCTIONS, TOOLS)
