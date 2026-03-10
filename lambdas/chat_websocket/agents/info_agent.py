import uuid
from dynamic_tool_wrapper.dynamic_tool_wrapper import DynamicToolWrapper
from tools.web_search.bundled_tools import TOOLS as WEB_TOOLS
from llm_config import get_llm
from tools.web_search.serp.bundled_tools import TOOLS as SERP_TOOLS
from tools.apify.bundled_tools import TOOLS as APIFY_TOOLS
from tools.gsuite.bundled_tools import TOOLS as GSUITE_TOOLS
from tools.archival_memory.bundled_tools import TOOLS as ARCHIVAL_MEMORY_TOOLS
from tools.document_memory.bundled_tools import TOOLS as DOCUMENT_MEMORY_TOOLS
from tools.miro.bundled_tools import TOOLS as MIRO_TOOLS
from tools.notion.bundled_tools import TOOLS as NOTION_TOOLS
from tools.spotify.bundled_tools import TOOLS as SPOTIFY_TOOLS
from globals.utils import ResourceUsageTracker

from agents.prompts.descriptions.info_agent import PROMPT as AGENT_DESCRIPTION
from agents.prompts.instructions.info_agent import PROMPT as AGENT_INSTRUCTIONS
from tools.testing.website_testing_tool import TOOLS as WEBSITE_TESTING

from data_classes.agents import Agent

# This is deprecated
AGENT_NAME = "InfoAgent"

TOOLS = (
    WEBSITE_TESTING
    + WEB_TOOLS
    + SERP_TOOLS
    + APIFY_TOOLS
    + GSUITE_TOOLS
    + MIRO_TOOLS
    + NOTION_TOOLS
    + SPOTIFY_TOOLS
    + ARCHIVAL_MEMORY_TOOLS
    + DOCUMENT_MEMORY_TOOLS
)

# Initialize these as None, they will be set up asynchronously
info_agent = None


async def setup_info_agent():
    resource_usage_tracker = await ResourceUsageTracker.create(
        usage_name="Info Agent",
        usage_description="Resource usage related to info agent",
    )
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker.id)
    return Agent(llm, AGENT_NAME, AGENT_DESCRIPTION, AGENT_INSTRUCTIONS, TOOLS)
