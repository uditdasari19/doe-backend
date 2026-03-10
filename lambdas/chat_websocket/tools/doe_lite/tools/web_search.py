import requests
import os
import asyncio
from langchain_core.tools import tool
from tavily import TavilyClient
from langchain_core.runnables import RunnableConfig

tavily_client = TavilyClient()


async def execute_tavily_search(query: str) -> dict:
    """
    Executes a search query using the Tavily API and returns the response.
    """
    response = tavily_client.search(
        query,
        include_image_descriptions=True,
        max_results=3,
    )
    return response


async def search_perplexity(query: str) -> str:
    """
    Performs a search using the Perplexity API and returns the response content.

    Args:
        query (str): The search query to execute

    Returns:
        str: The content of the response from the first choice
    """
    url = "https://api.perplexity.ai/chat/completions"
    api_key = os.getenv("PERPLEXITY_API_KEY")
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    payload = {
        "model": "llama-3.1-sonar-small-128k-online",
        "messages": [
            {
                "role": "system",
                "content": "Be precise and concise. Include sources for your information.",
            },
            {"role": "user", "content": query},
        ],
        "temperature": 0.2,
        "top_p": 0.9,
        "return_images": False,
        "return_related_questions": False,
        "search_recency_filter": "month",
        "top_k": 0,
        "stream": False,
        "presence_penalty": 0,
        "frequency_penalty": 1,
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        json_response = response.json()
        content = json_response["choices"][0]["message"]["content"]
        citations = json_response["choices"][0]["message"].get("citations", [])

        if citations:
            content += "\n\nSources:"
            for citation in citations:
                content += f"\n- {citation['url']}"

        return content

    except requests.exceptions.RequestException as e:
        raise Exception(f"Error calling Perplexity API: {str(e)}")


@tool
async def web_search(
    search_query: str,
    search_motivation: str,
    config: RunnableConfig = None,
):
    """ "
    Tool to be used for web search.  Performs a web search and returns the results.

    Parameters:
        search_query (str): query which would be searched online.
        search_motivation (str): motivation behind searching web
    """

    tavily_task = execute_tavily_search(search_query)
    perplexity_task = search_perplexity(search_query)

    response, perplexity_results = await asyncio.gather(tavily_task, perplexity_task)

    return str(
        {
            "info_from_google_search": response,
            "info_from_perplexity": perplexity_results,
        }
    )
