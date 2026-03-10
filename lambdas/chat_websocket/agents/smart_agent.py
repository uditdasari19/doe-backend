from globals.utils import ResourceUsageTracker
from llm_config import get_llm
from data_classes.agents import Agent

from tools.code_assistant.bundled_tools import TOOLS as CODE_ASSISTANT_TOOLS
from tools.reasoning.bundled_tools import TOOLS as REASONING_TOOLS
from tools.web_search.simple_web_search import simple_web_search
from tools.testing.website_testing_tool import TOOLS as WEBSITE_TESTING
from agents.prompts.descriptions.smart_agent import PROMPT as AGENT_DESCRIPTION
from agents.prompts.instructions.smart_agent import PROMPT as AGENT_INSTRUCTIONS

AGENT_NAME = "SmartAgent"

TOOLS = CODE_ASSISTANT_TOOLS + REASONING_TOOLS + WEBSITE_TESTING + [simple_web_search]

# Initialize these as None, they will be set up asynchronously
smart_agent = None


async def setup_smart_agent():
    smart_agent_resource_usage_tracker = await ResourceUsageTracker.create(
        usage_name="Smart Agent",
        usage_description="Resource usage related to smart agent",
    )
    llm = get_llm(resource_usage_tracker_id=smart_agent_resource_usage_tracker.id)
    return Agent(llm, AGENT_NAME, AGENT_DESCRIPTION, AGENT_INSTRUCTIONS, TOOLS)
