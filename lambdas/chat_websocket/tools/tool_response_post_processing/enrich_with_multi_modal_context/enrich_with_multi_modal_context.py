import re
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


async def enrich_with_multi_modal_context(
    content_focus: str = "",
    tool_response: str = "",
    resource_usage_tracker_id: str = None,
) -> str:
    """
    Enriches a tool response by extracting context from multimedia links using type-specific routers.
    Only processes links that are relevant to the content focus.
    """
    # Initialize routers
    routers = [VideoRouter(), ImageRouter()]
    links = re.findall(r"(https?://[^\s]+)", tool_response)
    enriched_response = tool_response

    # Filter relevant links using LLM
    if links:
        prompt = f"""Given the content focus: {content_focus}
        And this content: {tool_response}
        Analyze the context in which each link appears. Links within the main content body are likely relevant,
        while links in sections like "Related Articles" or navigation menus are likely not.
        Return only the links that are integral to understanding the main content.
        Return only the links as a comma-separated list."""

        response = await get_llm(
            resource_usage_tracker_id=resource_usage_tracker_id
        ).invoke(prompt)
        relevant_links = re.findall(r"(https?://[^\s]+)", response.content)
        print(f"Relevant links: {relevant_links}")
        links = [link for link in links if link in relevant_links]

    for link in links:
        try:
            # Step 1: Determine the appropriate router
            file_info = detect_file_info(link)
            if file_info.file_type == FileType.UNKNOWN:
                continue

            # Step 2: Route to appropriate handler and process
            for router in routers:
                if router.can_handle(link, file_info.content_type):
                    context = router.process(link)
                    if context:
                        enriched_response = enriched_response.replace(
                            link, f"{link} [Content: {context}]"
                        )
                    break

        except Exception as e:
            print(f"Error processing link {link}: {str(e)}")

    return enriched_response


if __name__ == "__main__":
    test_text = """

    Here are some amazing space images:
    - Mars Surface: https://photojournal.jpl.nasa.gov/jpeg/PIA22512.jpg
    - Saturn's Rings: https://photojournal.jpl.nasa.gov/jpeg/PIA21345.jpg
    - Jupiter's Moons: https://photojournal.jpl.nasa.gov/jpeg/PIA23456.jpg
    """

    content_focus = "Focus on Jupiter's moons"
    enriched_response = enrich_with_multi_modal_context(content_focus, test_text)
    print("Original text:\n", test_text)
    print("\nEnriched text:\n", enriched_response)
