from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def yahoo_search(
    query: Annotated[str, "The search query to be executed"],
    num_results: Annotated[int, "Number of results to return"] = 10,
    search_type: Annotated[str, "Type of search results"] = "web",
    region: Annotated[str, "Region for search results"] = "us",
    time_period: Annotated[str, "Time period for results"] = None,
    vertical: Annotated[str, "Vertical search type"] = None,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Yahoo search using SerpAPI and returns search results.

    Args:
        query (str): The search query to execute.
            Example: "latest technology news"
        num_results (int, optional): Number of results to return (1-50).
            Example: 10
        search_type (str, optional): Type of search results.
            Options: ["web", "images", "news", "video"]
            Example: "web"
        region (str, optional): Region for search results.
            Options: ["us", "uk", "fr", "de", "it", "es", "br", "in", "jp", "au"]
            Example: "us"
        time_period (str, optional): Time period for results.
            Options: ["past_day", "past_week", "past_month", "past_year"]
            Example: "past_week"
        vertical (str, optional): Vertical search type.
            Options: ["default", "images", "news", "shopping", "local"]
            Example: "news"

    """
    print("////////////////////////////////////// Yahoo search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {
        "engine": "yahoo",
        "p": query,
        "api_key": api_key,
        "num": num_results,
        "region": region,
    }

    if search_type:
        params["type"] = search_type
    if time_period:
        params["time"] = time_period
    if vertical:
        params["vertical"] = vertical

    response = requests.get("https://serpapi.com/search", params=params)
    results = response.json()

    formatted_results = []
    if "organic_results" in results:
        for result in results["organic_results"]:
            formatted_result = {
                "title": result.get("title", ""),
                "link": result.get("link", ""),
                "snippet": result.get("snippet", ""),
                "source": result.get("source", ""),
                "date": result.get("date", ""),
                "thumbnail": result.get("thumbnail", ""),
                "rich_data": result.get("rich_data", {}),
            }
            formatted_results.append(formatted_result)

    return str(formatted_results)


# Example usage
if __name__ == "__main__":
    print("\nExample Yahoo Search:")
    print(
        yahoo_search(
            query="latest technology news",
            num_results=5,
            search_type="web",
            region="us",
            time_period="past_week",
            vertical="news",
        )
    )
