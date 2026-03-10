import uuid
from langgraph.prebuilt import ToolNode
from dynamic_tool_wrapper.dynamic_tool_wrapper import DynamicToolWrapper
from llm_config import get_llm
from tools.web_search.zenrows import fetch_website_content_in_markdown
from tools.web_search.serp.google_search import google_search
from tools.web_search.serp.bundled_tools import TOOLS as SERP_TOOLS
from tools.apify.bundled_tools import TOOLS as APIFY_TOOLS
from tools.gsuite.bundled_tools import TOOLS as GSUITE_TOOLS
from tools.archival_memory.bundled_tools import TOOLS as ARCHIVAL_MEMORY_TOOLS
from tools.document_memory.bundled_tools import TOOLS as DOCUMENT_MEMORY_TOOLS
from tools.miro.bundled_tools import TOOLS as MIRO_TOOLS
from tools.web_search.bundled_tools import TOOLS as WEB_TOOLS
from tools.notion.bundled_tools import TOOLS as NOTION_TOOLS

from globals.utils import ResourceUsageTracker

TOOLS = WEB_TOOLS + SERP_TOOLS + APIFY_TOOLS + GSUITE_TOOLS + MIRO_TOOLS + NOTION_TOOLS


async def model_with_tools_async(resource_usage_tracker_id: str):
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)

    TOOLS = [
        #  fetch_website_content_in_markdown,
        DynamicToolWrapper(tool=google_search),
    ]

    # Define the model with tools
    return llm.bind_tools(TOOLS)
