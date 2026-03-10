from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig

@tool
def google_shopping_search(
    query: Annotated[str, "The product search query"],
    min_price: Annotated[float, "Minimum price filter"] = None,
    max_price: Annotated[float, "Maximum price filter"] = None,
    sort_by: Annotated[str, "Sort order for results"] = None,
    condition: Annotated[str, "Product condition filter"] = None,
    free_shipping: Annotated[bool, "Filter for free shipping"] = False,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Shopping search using SerpAPI and returns product listings.

    Args:
        query (str): The product search query.
            Example: "Macbook M3"
        min_price (float, optional): Minimum price filter.
            Example: 1000.0
        max_price (float, optional): Maximum price filter.
            Example: 2000.0
        sort_by (str, optional): Sort order for results.
            Options: ["price_low", "price_high", "review_high"]
            Example: "price_low"
        condition (str, optional): Product condition filter.
            Options: ["new", "used", "refurbished"]
            Example: "new"
        free_shipping (bool, optional): Filter for free shipping.
            Example: True
    """
    print("////////////////////////////////////// Google shopping search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        return "Error: SERPAPI_API_KEY environment variable not set"

    params = {
        "engine": "google_shopping",
        "q": query,
        "api_key": api_key,
        "gl": "us",  # Search in US
        "hl": "en"   # Language in English
    }

    # Add optional filters
    if min_price is not None:
        params["price_low"] = min_price
    if max_price is not None:
        params["price_high"] = max_price
    if sort_by:
        params["sort"] = sort_by
    if condition:
        params["condition"] = condition
    if free_shipping:
        params["free_shipping"] = "true"

    try:
        response = requests.get("https://serpapi.com/search", params=params)
        response.raise_for_status()
        results = response.json()

        # Format the response according to the API structure
        formatted_results = {
            "search_information": results.get("search_information", {}),
            "shopping_results": []
        }

        # Process shopping results
        if "shopping_results" in results:
            formatted_results["shopping_results"] = [{
                "title": item.get("title", ""),
                "price": item.get("price", ""),
                "extracted_price": item.get("extracted_price"),
                "source": item.get("source", ""),
                "rating": item.get("rating"),
                "reviews": item.get("reviews"),
                "link": item.get("link", ""),
                "thumbnail": item.get("thumbnail", ""),
                "delivery": item.get("delivery", ""),
                "extensions": item.get("extensions", []),
                "tag": item.get("tag", ""),
                "second_hand_condition": item.get("second_hand_condition", "")
            } for item in results["shopping_results"]]

        # Add filters if present
        if "filters" in results:
            formatted_results["filters"] = results["filters"]

        # Add related searches if present
        if "related_searches" in results:
            formatted_results["related_searches"] = results["related_searches"]

        return str(formatted_results)

    except requests.RequestException as e:
        return f"Error making request: {str(e)}"
    except Exception as e:
        return f"Error processing results: {str(e)}"

if __name__ == "__main__":
    # Example usage
    print("\nExample Google Shopping Search:")
    result = google_shopping_search(
        query="Macbook M3",
        min_price=1000,
        max_price=2000,
        sort_by="price_low",
        free_shipping=True
    )
    print(result)