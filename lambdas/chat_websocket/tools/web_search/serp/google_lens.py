from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def google_lens_search(
    image_url: Annotated[str, "URL of the image to analyze"],
    language: Annotated[str, "Language for results"] = "en",
    region: Annotated[str, "Region/country code"] = "us",
    config: RunnableConfig = None,
) -> dict:
    """Performs a Google Lens analysis using SerpAPI.

    Args:
        image_url (str): URL of the image to analyze
        language (str, optional): Language code for results. Defaults to "en"
        region (str, optional): Geographic location code. Defaults to "us"
        max_results (int, optional): Maximum number of results to return. Defaults to 10, maximum 5000

    Returns:
        dict: Google Lens search results containing visual matches and related data

    Example Request:
        google_lens_search(
            image_url="https://i.imgur.com/example.jpg",
            language="en",
            region="us",
            max_results=5000
        )
    """
    print("////////////////////////////////////// Google lens search", image_url)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {
        "engine": "google_lens",
        "url": image_url,
        "api_key": api_key,
        "hl": language,
        "gl": region,
        "no_cache": True,
    }

    response = requests.get("https://serpapi.com/search", params=params)
    if response.status_code != 200:
        raise Exception(f"API request failed with status code: {response.status_code}")

    return response.json()


# Example usage
if __name__ == "__main__":
    print("\nExample Google Lens Search:")
    try:
        results = google_lens_search(
            image_url="https://i.imgur.com/HBrB8p0.png",
            language="en",
            region="us",
        )
        print(results)
    except Exception as e:
        print(f"Error: {str(e)}")
