import os
import requests

serpapi_api_key = "afd31222d7ace7ee687c00a5e1bcdeb39a565bf690920ee24f62379c61040f73"

print(serpapi_api_key)


def perform_video_search(query: str) -> list:
    """
    Performs a video search using YouTube via SerpAPI and returns the URLs of the top 3 video results.
    """
    params = {
        "engine": "youtube",
        "search_query": query,
        "gl": "us",
        "hl": "en",
        "api_key": serpapi_api_key,
        "num": 3,  # Limit to top 3 results
    }

    response = requests.get("https://serpapi.com/search", params=params)
    results = response.json()
    print(results)


perform_video_search("https://www.youtube.com/watch?v=XEjLoHdbVeE")
