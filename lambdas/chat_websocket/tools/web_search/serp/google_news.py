from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def google_news_search(
    query: Annotated[str, "The news search query"],
    time_period: Annotated[str, "Time period for news results"] = None,
    country: Annotated[str, "Country code for news"] = "us",
    language: Annotated[str, "Language of news articles"] = "en",
    sort_by: Annotated[str, "Sort order for results"] = None,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google News search using SerpAPI and returns news articles.

    Args:
        query (str): The news search query.
            Example: "artificial intelligence developments"
        time_period (str, optional): Time period for news results.
            Options: ["1h", "1d", "7d", "1m", "1y"]
            Example: "1d"
        country (str, optional): Two-letter country code.
            Options: ["us", "uk", "fr", "de", "it", "es", "au", "ca", "in", "jp"]
            Example: "uk"
        language (str, optional): Language code.
            Options: ["en", "es", "fr", "de", "it", "pt", "ar", "hi", "ja", "zh"]
            Example: "en"
        sort_by (str, optional): Sort order for results.
            Options: ["date", "relevance"]
            Example: "date"
    """
    print("////////////////////////////////////// Google news search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {
        "engine": "google_news",
        "q": query,
        "api_key": api_key,
        "country": country,
        "hl": language,
    }

    if time_period:
        params["time"] = time_period
    if sort_by:
        params["sort_by"] = sort_by

    response = requests.get("https://serpapi.com/search", params=params)
    results = response.json()

    formatted_results = []
    if "news_results" in results:
        for article in results["news_results"]:
            formatted_article = {
                "title": article.get("title", ""),
                "link": article.get("link", ""),
                "source": {
                    "name": article.get("source", {}).get("name", ""),
                    "icon": article.get("source", {}).get("icon", ""),
                    "authors": article.get("source", {}).get("authors", []),
                },
                "date": article.get("date", ""),
                "snippet": article.get("snippet", ""),
                "thumbnail": article.get("thumbnail", ""),
                "type": article.get("type", ""),
            }
            formatted_results.append(formatted_article)
    return str(formatted_results)


# Example usage
if __name__ == "__main__":
    print("\nExample Google News Search:")
    print(
        google_news_search(
            query="nuclear fusion energy breakthrough developments 2023 2024",
            time_period="1d",
            country="us",
            language="en",
            sort_by="date",
        )
    )
