from typing import Annotated
import os
import requests
import json 
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def google_reverse_image_search(
    image_url: Annotated[str, "URL of the image to search"],
    safe_search: Annotated[bool, "Enable safe search"] = True,
    region: Annotated[str, "Region for search results"] = "us",
    include_shopping: Annotated[bool, "Include shopping results"] = False,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Reverse Image Search using SerpAPI and returns matching results.

    Args:
        image_url (str): URL of the image to search.
            Example: "https://example.com/image.jpg"
        safe_search (bool, optional): Enable safe search filtering.
            Example: True
        region (str, optional): Region for search results.
            Options: ["us", "uk", "fr", "de", "it", "es", "au", "br", "ca", "jp"]
            Example: "us"
        include_shopping (bool, optional): Include shopping results.
            Example: False
    """
    return str(google_reverse_image_search_util(image_url, safe_search, region, include_shopping))

from dotenv import load_dotenv

load_dotenv()

def google_reverse_image_search_util(
    image_url: str,
    safe_search: bool = True,
    region: str = "us",
    include_shopping: bool = False,
) -> str:
    
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {
        "engine": "google_reverse_image",
        "image_url": image_url,
        "api_key": api_key,
        "safe": "active" if safe_search else "off",
        "gl": region,
    }

    if include_shopping:
        params["tbm"] = "shop"

    try:
        response = requests.get("https://serpapi.com/search", params=params)
        response.raise_for_status()  # Raise an exception for bad status codes
        results = response.json()

        formatted_results = {
            "search_information": results.get("search_information", {}),
            "image_results": [],
            "inline_images": [],
            "knowledge_graph": results.get("knowledge_graph", {}),
        }

        if "image_results" in results:
            formatted_results["image_results"] = [
                {
                    "title": result.get("title", ""),
                    "link": result.get("link", ""),
                    "source": result.get("source", ""),
                    "thumbnail": result.get("thumbnail", ""),
                    "snippet": result.get("snippet", ""),
                }
                for result in results["image_results"]
            ]

        if "inline_images" in results:
            formatted_results["inline_images"] = [
                {
                    "title": img.get("title", ""),
                    "link": img.get("link", ""),
                    "source": img.get("source", ""),
                    "thumbnail": img.get("thumbnail", ""),
                    "original": img.get("original", ""),
                }
                for img in results["inline_images"]
            ]

        return formatted_results

    except requests.RequestException as e:
        return f"Error making request: {str(e)}"
    except Exception as e:
        return f"Error processing results: {str(e)}"


# Example usage
if __name__ == "__main__":
    # Use a real image URL for testing
    test_image_url = "https://www.thesun.co.uk/wp-content/uploads/2024/11/f4b4600a-84d2-4467-95a7-d1801882034b.jpg?strip=all&w=960"

    print("\nExample Google Reverse Image Search:")
    result = google_reverse_image_search_util(
        image_url=test_image_url,
        safe_search=True,
        region="us",
        include_shopping=True,
    )
    print(json.dumps(result, indent=4))
