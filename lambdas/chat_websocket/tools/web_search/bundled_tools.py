from tools.web_search.fetch_context_from_image import fetch_context_from_image
from tools.web_search.zenrows import fetch_website_content_in_markdown
from tools.web_search.fetch_context_from_gif import fetch_context_from_gif
from tools.web_search.fetch_content_from_stack_exchange import (
    fetch_content_from_stack_exchange,
)
from tools.web_search.fetch_context_from_video import fetch_context_from_video
from tools.web_search.fetch_context_from_audio import fetch_context_from_audio

from dynamic_tool_wrapper.dynamic_tool_wrapper import (
    DynamicToolWrapper,
)


TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in [
        fetch_website_content_in_markdown,
        fetch_context_from_video,
        fetch_context_from_image,
        fetch_content_from_stack_exchange,
        fetch_context_from_gif,
        fetch_context_from_audio,
    ] 
    # + SP_GLOBAL_COMMODITY_INSIGHTS_TOOLS (will add this back onse auth is sorted)
    

]
