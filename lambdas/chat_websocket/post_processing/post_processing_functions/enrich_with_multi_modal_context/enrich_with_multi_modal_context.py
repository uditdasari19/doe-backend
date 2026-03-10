import re
from globals.utils import add_citations
from multimedia_processing.dataclasses.file_info import (
    FileType,
)
from multimedia_processing.utils.detect_file_info import (
    detect_file_info,
)
from multimedia_processing.routers.video_router import (
    VideoRouter,
)
from multimedia_processing.routers.image_router import (
    ImageRouter,
)
from llm_config import get_llm
from typing import Any, Optional
from dotenv import load_dotenv
from langchain_core.runnables.config import RunnableConfig

from post_processing.post_processing_functions.enrich_with_multi_modal_context.utils.utils import (
    get_citations_from_tool_metadata,
)

load_dotenv()


async def enrich_with_multi_modal_context(
    tool_name: str,
    tool_response: Any,
    kwargs: dict,
    config: Optional[RunnableConfig] = None,
) -> str:
    """
    Enriches a tool response by extracting context from multimedia links using type-specific routers.
    Only processes links that are relevant to the content focus.

    Args:
        tool_response (str): The response string from the tool.
        kwargs (dict): Additional arguments including 'content_focus'.

    Returns:
        str: The enriched tool response with additional context.
    """
    print("Executing enrich_with_multi_modal_context")

    content_focus = kwargs.get("content_focus", "Everything listed is important.")
    configurable = config.get("configurable", {})
    resource_usage_tracker_id = configurable.get("resource_usage_tracker_id", None)

    # Record the citations globally to return at the end.
    add_citations(
        get_citations_from_tool_metadata(tool_name, kwargs, resource_usage_tracker_id)
    )
    tool_response = str(tool_response)

    # Initialize routers
    routers = [VideoRouter(), ImageRouter()]
    links = re.findall(r"https?://[^\s):]+", tool_response)

    enriched_response = tool_response

    # Filter relevant links using LLM
    if links:
        prompt = f"""Given the content focus: {content_focus}
        And this content: {tool_response}
        Analyze the context in which each link appears and return only direct links to:
        - Images (jpg, jpeg, png, gif, etc.)
        - Videos (mp4, mov, avi, etc.)
        - Audio files (mp3, wav, etc.)
        
        Only include links that are integral to understanding the main content.
        Return the links as a comma-separated list.
        Exclude any other types of links including social media, article pages, or website URLs."""

        response = await get_llm(
            resource_usage_tracker_id=resource_usage_tracker_id
        ).ainvoke(prompt)
        # Remove trailing slash from links if present
        relevant_links = [
            link.rstrip("/")
            for link in re.findall(r"(https?://[^\s,]+)", response.content)
        ]

        for link in relevant_links:
            try:
                # Step 1: Determine the appropriate router
                file_info = detect_file_info(link)
                if file_info.file_type == FileType.UNKNOWN:
                    # print("Unknown file type, skipping link: ", link)
                    continue

                # Step 2: Route to appropriate handler and process
                for router in routers:
                    if router.can_handle(link, file_info.content_type):
                        context = router.process(link)
                        if context:
                            enriched_response = enriched_response.replace(
                                link, f"{link} [Content: {context}]"
                            )
                        # Record the multi modal citations.
                        add_citations([link])
                        break

            except Exception as e:
                print(f"Error processing link {link}: {str(e)}")
    return enriched_response
