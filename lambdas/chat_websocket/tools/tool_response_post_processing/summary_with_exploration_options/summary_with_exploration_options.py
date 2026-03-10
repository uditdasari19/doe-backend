from typing import Optional
from llm_utils.gemini import GeminiPro1_5, query_gemini_pro_1_5


async def generate_summary_with_exploration_options(
    content_focus: str, tool_response: str, resource_usage_tracker_id: str
) -> Optional[str]:
    """
    Generates a concise summary of the tool response along with potential exploration options.

    Args:
        content_focus (str): The focus area to filter and fetch relevant exploration options
        tool_response (str): The response from a tool that needs to be summarized

    Returns:
        Optional[str]: String containing summary and exploration options formatted response,
                      or None if processing fails
    """

    prompt = f"""Analyze the following content and provide:
1. A concise 1-2 line summary of the key information
2. A focused list of relevant URLs related to {content_focus}, including:
   - List as many relevant URLs from the content as you can find (minimum 3)
   - Each URL must be listed in this format:
     "<URL> - <description/context of what this link is about>"
   - Include the complete URL in each case, not just descriptions
   - Only include URLs that are relevant to {content_focus}

Content:
{tool_response}

Format your response exactly as:
SUMMARY: <1-2 line summary>
EXPLORATION_OPTIONS:
[List all relevant URLs with descriptions in the format specified above]"""

    try:
        response = await GeminiPro1_5(
            resource_usage_tracker_id=resource_usage_tracker_id
        ).ainvoke(prompt)
        return response.content

    except Exception as e:
        print(f"Error generating summary with exploration options: {str(e)}")
        print(f"Full error details: {repr(e)}")
        return None
