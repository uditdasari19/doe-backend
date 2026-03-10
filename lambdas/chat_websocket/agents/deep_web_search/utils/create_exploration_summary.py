from typing import List
import uuid

from dynamic_tool_wrapper.dynamic_tool_wrapper import DynamicToolWrapper
from llm_config import get_llm
from tools.web_search.serp.bing_search import bing_search
from tools.web_search.serp.google_jobs import google_jobs_search
from tools.web_search.serp.google_news import google_news_search
from tools.web_search.serp.google_scholar import google_scholar_search
from tools.web_search.serp.google_search import google_search


async def create_exploration_summary(
    past_steps: List[str], resource_usage_tracker_id: str
) -> str:
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)
    prompt = (
        "Create a concise summary of what happended till now using past steps given to you at the end of the prompt. The user will be asking a question in the first step then the agent will be exploring the web and invoking tools. The summary should be about what happened till now and what the agent is doing now. The summary should be clear, well-structured, and under 1000 words:\n\n"
        + "\n".join(str(past_steps))
    )
    response = await llm.ainvoke(prompt)
    print("exploration summary", response)
    return response


if __name__ == "__main__":
    tool = DynamicToolWrapper(tool=google_search)
    print(
        tool.invoke(
            {
                "user_id": "uditdasari",
                "query": "nuclear fusion energy breakthrough developments 2023 2024",
                "agent_loop_id": "123",
                "content_focus": "nuclear fusion energy breakthrough developments 2023 2024",
            }
        )
    )
