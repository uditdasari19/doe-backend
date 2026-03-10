from typing import Annotated
from langchain_core.tools import tool
from tavily import TavilyClient
from langchain.schema.runnable import RunnableConfig

from tools.web_search.utils.perplexity_api import search_perplexity

tavily_client = TavilyClient()


def execute_tavily_search(query: str) -> dict:
    """
    Executes a search query using the Tavily API and returns the response.
    """
    response = tavily_client.search(
        query,
        include_image_descriptions=True,
        max_results=3,
    )
    return response


@tool
def simple_web_search(
    query: Annotated[str, "The search query to be executed."],
    config: RunnableConfig = None,
) -> str:
    """
    Performs a web search and returns the results. The results include the URL, title, description, and image URL/description for each result.
    This is suitable for answering quick Q&A questions and retrieving general real-time information from the web.
    """
    print(
        "//////////////////////////////////////////////////////////////////////Received simple_web_search query:",
        query,
    )

    response = execute_tavily_search(query)
    perplexity_results = search_perplexity(query)

    return str(
        {
            "info_from_google_search": response,
            "info_from_perplexity": perplexity_results,
        }
    )
