from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
import json
import sys


@tool
def google_immersive_product_search(
    page_token: Annotated[str, "Token needed to show more product info"],
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Immersive Product search using SerpAPI to get 3D/AR views and product details.

    Args:
        page_token (str): Required token from Google Shopping product page with 3D/AR view

    Example Request:
        result = google_immersive_product_search(
            page_token="eyJlaSI6IlN3..."  # Token from Google Shopping product page
        )
    """
    print(
        "////////////////////////////////////// Google immersive product search",
        page_token,
    )
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    if not page_token:
        raise ValueError("page_token is required for Google Immersive Product search")

    params = {
        "engine": "google_immersive_product",
        "page_token": page_token,
        "api_key": api_key,
    }

    try:
        response = requests.get("https://serpapi.com/search", params=params)
        response.raise_for_status()

        # Parse and format the response
        result = response.json()

        # Clean up truncated URLs in the response
        if "product_results" in result and "thumbnails" in result["product_results"]:
            # Keep only complete URLs
            result["product_results"]["thumbnails"] = [
                url
                for url in result["product_results"]["thumbnails"]
                if not url.endswith("?") and "..." not in url
            ]

        # Return the formatted JSON string with maximum width
        return json.dumps(result, indent=2, ensure_ascii=False)

    except requests.exceptions.RequestException as e:
        raise Exception(f"API request failed: {str(e)}")
    except json.JSONDecodeError as e:
        raise Exception(f"Failed to parse API response as JSON: {str(e)}")
    except Exception as e:
        raise Exception(f"Unexpected error: {str(e)}")


# Example usage
if __name__ == "__main__":
    print("\nExample Google Immersive Product Search:")

    # Example page token from the documentation
    try:
        result = google_immersive_product_search(
            page_token="eyJlaSI6IlN3clNZcmFlRnFETXdia1A0Y20zMkFvIiwiY2F0YWxvZ2lkIjoiMTU5NTU5MzkxODU0NTAwMDU3MjUiLCJ2YyI6IjI1OTQ0NzAwMTQxODE5NDE0ODgiLCJ2c2MiOiI2NjYyMzE2OTMzMjUwMjk2MDcwIiwiaGVhZGxpbmVPZmZlckRvY2lkIjoiMTMxOTk2NzY4MTI5MDY4NTQ5MDEiLCJpbWFnZURvY2lkIjoiMTgwMDcyMTg2NzgwOTA4Nzg3OTUiLCJyZHMiOiJQQ182MDUyMTgzNjI1MTU3Mzc5NjAxfFBST0RfUENfNjA1MjE4MzYyNTE1NzM3OTYwMSIsInF1ZXJ5IjoibWVucytzd2VhdGVyIn0="
        )
        print(result)
    except Exception as e:
        print(f"Error: {e}")
