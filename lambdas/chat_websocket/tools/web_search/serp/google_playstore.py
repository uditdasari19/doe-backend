from typing import Annotated
import os
from langchain_core.tools import tool
import requests
from langchain_core.runnables import RunnableConfig


@tool
def google_playstore_search(
    query: Annotated[str, "The app search query"],
    category: Annotated[str, "App category"] = None,
    price: Annotated[str, "Price filter"] = None,
    rating_min: Annotated[float, "Minimum rating"] = None,
    device_type: Annotated[str, "Device type"] = None,
    sort_by: Annotated[str, "Sort order"] = None,
    include_details: Annotated[bool, "Include detailed app info"] = True,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Play Store search using SerpAPI and returns app listings.

    Args:
        query (str): The app search query.
            Example: "photo editor"
        category (str, optional): App category filter.
            Options: ["GAME", "FAMILY", "PRODUCTIVITY", "SOCIAL", "COMMUNICATION",
                     "TOOLS", "ENTERTAINMENT", "PHOTOGRAPHY", "MUSIC_AND_AUDIO"]
            Example: "PHOTOGRAPHY"
        price (str, optional): Price filter.
            Options: ["free", "paid", "all"]
            Example: "free"
        rating_min (float, optional): Minimum rating filter (0-5).
            Example: 4.5
        device_type (str, optional): Device type filter.
            Options: ["phone", "tablet", "tv", "wear"]
            Example: "phone"
        sort_by (str, optional): Sort order for results.
            Options: ["rating", "newest", "relevance", "popularity"]
            Example: "rating"
        include_details (bool, optional): Include detailed app information.
            Example: True
    """
    print("////////////////////////////////////// Google playstore search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    # Updated base parameters
    params = {
        "api_key": api_key,
        "engine": "google_play",
        "q": query,
        "gl": "us",
        "hl": "en",
        "store": "apps",
    }

    # Add optional parameters with correct parameter names
    if category:
        params["category"] = category
    if price:
        params["price"] = price
    if rating_min:
        params["rating"] = rating_min
    if device_type:
        params["device"] = device_type
    if sort_by:
        params["sort"] = sort_by

    try:
        # Replace serpapi.search with requests
        url = "https://serpapi.com/search"
        response = requests.get(url, params=params)
        response.raise_for_status()  # Raise exception for bad status codes
        results = response.json()

        # Rest of the code remains the same
        print("Raw API Response:", results)

        formatted_results = []

        # Handle search_results (changed from organic_results)
        if "search_results" in results:
            for app in results["search_results"]:
                formatted_app = {
                    "basic_info": {
                        "title": app.get("title", ""),
                        "developer": app.get("developer", ""),
                        "icon_url": app.get("thumbnail", ""),
                        "category": app.get("category", ""),
                    },
                    "metrics": {
                        "rating": app.get("rating", 0),
                        "reviews_count": app.get("reviews", 0),
                        "installs": app.get("installs", ""),
                        "size": app.get("size", ""),
                    },
                    "pricing": {
                        "price": app.get("price", "Free"),
                        "has_iap": app.get("has_iap", False),
                        "iap_range": app.get("iap_range", ""),
                    },
                }

                if include_details:
                    formatted_app.update(
                        {
                            "details": {
                                "description": app.get("description", ""),
                                "features": app.get("features", []),
                                "last_updated": app.get("last_updated", ""),
                                "version": app.get("version", ""),
                                "android_version": app.get("android_version", ""),
                            },
                            "visuals": {
                                "screenshots": app.get("screenshots", []),
                                "video_url": app.get("video_url", ""),
                            },
                            "safety": {
                                "content_rating": app.get("content_rating", ""),
                                "privacy_policy": app.get("privacy_policy", ""),
                                "permissions": app.get("permissions", []),
                            },
                            "similar_apps": [],
                        }
                    )

                formatted_results.append(formatted_app)

        return str(formatted_results)

    except Exception as e:
        print(f"Full error: {str(e)}")
        return f"Error searching Play Store: {str(e)}"


# Example usage
if __name__ == "__main__":
    print("\nExample Google Play Store Search:")
    result = google_playstore_search(
        query="facebook",
        category=None,
        price=None,
        rating_min=None,
        device_type=None,
        sort_by=None,
        include_details=True,
    )
    print(result)
