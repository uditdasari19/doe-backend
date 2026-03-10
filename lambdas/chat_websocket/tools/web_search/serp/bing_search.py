from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def bing_search(
    query: Annotated[str, "The search query to be executed"],
    num_results: Annotated[int, "Number of results to return"] = 1000,
    search_type: Annotated[str, "Type of search results"] = "web",
    market: Annotated[str, "Market/region for results"] = "en-US",
    safe_search: Annotated[str, "Safe search setting"] = "moderate",
    time_period: Annotated[str, "Time period for results"] = None,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Bing search using SerpAPI and returns search results.

    Args:
        query (str): The search query to execute.
            Example: "best restaurants in Seattle"
        num_results (int, optional): Number of results to return (1-5000).
            Example: 10
        search_type (str, optional): Type of search results to return.
            Options: ["web", "images", "news", "videos", "shopping"]
            Example: "web"
        market (str, optional): Market/region for results.
            Options: ["en-US", "en-GB", "fr-FR", "de-DE", "es-ES", "it-IT",
                     "ja-JP", "ko-KR", "pt-BR", "zh-CN"]
            Example: "en-US"
        safe_search (str, optional): Safe search setting.
            Options: ["strict", "moderate", "off"]
            Example: "moderate"
        time_period (str, optional): Time period for results.
            Options: ["past_24h", "past_week", "past_month", "past_year"]
            Example: "past_week"
    """
    print("////////////////////////////////////// Bing search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {
        "engine": "bing",
        "q": query,
        "api_key": api_key,
        "num": num_results,
        "mkt": market,
        "safe": safe_search,
    }

    if search_type:
        params["type"] = search_type
    if time_period:
        params["time"] = time_period

    response = requests.get("https://serpapi.com/search", params=params)
    results = response.json()
    formatted_results = []
    if "organic_results" in results:
        for result in results["organic_results"]:
            formatted_result = {
                "title": result.get("title", ""),
                "link": result.get("link", ""),
                "snippet": result.get("snippet", ""),
                "position": result.get("position", ""),
                "type": result.get("type", "organic"),
                "date": result.get("date", ""),
                "rich_snippet": result.get("rich_snippet", {}),
            }
            formatted_results.append(formatted_result)

    return str(formatted_results)


# Example usage
if __name__ == "__main__":
    print("\nExample Bing Search:")
    print(
        bing_search(
            query="problems with ai in modern society",
            num_results=1000,
            search_type="web",
            market="en-US",
            safe_search="moderate",
            time_period="past_week",
        )
    )
