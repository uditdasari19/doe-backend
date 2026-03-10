from typing import List
from llm_config import get_llm
from post_processing.post_processing_functions.enrich_with_multi_modal_context.classes.citations_from_tool_metadata import (
    CitationsFromToolMetadata,
)


def get_citations_from_tool_metadata(
    tool_name: str, kwargs: dict, resource_usage_tracker_id: str
) -> List[str]:
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)
    prompt = f"""Extract citations from the following tool execution:
    Tool Name: {tool_name}
    Tool Parameters: {str(kwargs)}

    Return a list of citations based on these rules:
    1. If there's a direct URL in the parameters, use that as the citation
    2. For search tools, use the search query as the citation
    3. For social media tools, construct citations using user IDs or post IDs
    4. For other tools, create appropriate citations based on the tool's purpose and parameters

    Format your response as a JSON object with a single key "citations" containing an array of strings. 
    Remember: There should only be urls in the citations.
    Example:
    {{"citations": ["url1", "url2", "url3"]}}"""

    response = llm.with_structured_output(CitationsFromToolMetadata).invoke(prompt)
    return response.citations
