import re
from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables.config import RunnableConfig


@tool
def google_search(
    content_focus: Annotated[
        str,
        "What kind of links/content we're looking for, only the links/sub topics that are mentioned or are relevant to content_focus will be returned for further exploration",
    ],
    user_id: Annotated[str, "The user id of the user "],
    query: Annotated[str, "The search query to be executed."],
    num_results: Annotated[int, "Number of results to return (default: 10)"] = 10,
    time_period: Annotated[str, "Time filter for results"] = None,
    country: Annotated[str, "Country code for search results"] = "us",
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google search using SerpAPI and returns the results.

    Args:
        content_focus (str): What kind of links/content we're looking for, only the links/sub topics that are mentioned or are relevant to content_focus will be returned for further exploration
        user_id (str): The user id of the user.
            Example: "123"
        query (str): The search query to execute.
            Example: "best restaurants in New York"
        num_results (int, optional): Number of results to return.
            Example: 5
        time_period (str, optional): Time filter for results.
            Options: ["past_hour", "past_24h", "past_week", "past_month", "past_year"]
            Example: "past_24h"
        country (str, optional): Two-letter country code.
            Options: ["us", "uk", "fr", "de", "it", "es", etc.]
            Example: "uk"
    """
    print("Calling Google search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {
        "engine": "google",
        "q": query,
        "gl": country,
        "hl": "en",
        "api_key": api_key,
        "num": num_results,
    }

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
                "date": result.get("date", ""),
            }
            formatted_results.append(formatted_result)

    return formatted_results
