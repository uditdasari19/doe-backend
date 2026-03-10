from typing import Optional
import uuid
from agents.deep_web_search.classes.report_creation_tool_invocation_response import (
    ReportCreationToolInvocationResponse,
)
from agents.deep_web_search.classes.tool_invocation_response import (
    ToolInvocationResponse,
)
from llm_config import get_llm


async def process_tool_response(
    messages, resource_usage_tracker_id
) -> Optional[ToolInvocationResponse]:
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)
    if not messages:
        return None

    last_message = messages[-1]

    # Check for tool_call_id to identify tool messages
    if not hasattr(last_message, "tool_call_id"):
        return None

    ai_message = messages[-2]

    # Extract tool arguments from AI message
    tool_args = {}
    if hasattr(ai_message, "tool_calls") and ai_message.tool_calls:
        try:
            # Handle the new message structure
            tool_args = ai_message.tool_calls[0]["args"]
        except Exception as e:
            print(f"Failed to get tool arguments: {e}")

    content = last_message.content
    tool_name = getattr(last_message, "name", "")

    try:
        structured_llm = llm.with_structured_output(ToolInvocationResponse)

        # Include tool arguments in the prompt
        classification_prompt = f"""Analyze this tool response and classify it based on these rules:
        1. If it's from a search tool (like google_search, bing_search, etc.):
           - Return 'search' type
           - Extract URLs from the response. For lines containing URLs followed by descriptions (e.g., 'http://example.com - Description here'), extract only the URL part
           - Set topic based on the tool arguments if provided, else extract topic from content
        2. If it's from a content exploration tool (like fetch_website_content, reddit_scraper, etc.):
           - Return 'explore' type
           - Set url to the URL from tool arguments if provided
           - Extract any URLs found in the content
           - Set exploration_summary to the summary of the tool response (don't include the URLs in the summary)
        Tool name: {tool_name}
        Tool arguments: {tool_args}
        Tool response: {content}
        
        Only include valid URLs (starting with http:// or https://) in the sublinks list.
        For search tools, use the search query from tool arguments as the topic if available.
        For explore tools, use the URL from tool arguments as the target URL if available."""

        result = await structured_llm.ainvoke(classification_prompt)
        result.sublinks = append_trailing_slash(result.sublinks)
        if result.type == "explore":
            result.url = append_trailing_slash([result.url])[0]
        return result

    except Exception as e:
        print(f"Unexpected error: {e}")
        print(f"Error type: {type(e)}")
        print(f"Tool name: {tool_name}")
        print(f"Content preview: {content[:200]}")
        # Fallback to basic classification if LLM fails
        if "search_results" in content or "search" in tool_name.lower():
            return ToolInvocationResponse(type="search", sublinks=[])
        return ToolInvocationResponse(
            type="explore", sublinks=[], exploration_summary=""
        )


def append_trailing_slash(urls: list) -> list:
    return [url + "/" if not url.endswith("/") else url for url in urls]


def process_report_creation_tool_response(
    messages,
) -> Optional[ReportCreationToolInvocationResponse]:
    if not messages:
        return None

    last_message = messages[-1]
    # Check for tool_call_id to identify tool messages
    if not hasattr(last_message, "tool_call_id"):
        return None
    content = last_message.content
    ai_message = messages[-2]

    # Extract tool arguments from AI message
    tool_args = {}
    if hasattr(ai_message, "tool_calls") and ai_message.tool_calls:
        try:
            # Handle the new message structure
            tool_args = ai_message.tool_calls[0]["args"]
        except Exception as e:
            print(f"Failed to get tool arguments: {e}")
    explored_topic = tool_args.get("query", "")
    return ReportCreationToolInvocationResponse(
        content=content, explored_topic=explored_topic
    )
