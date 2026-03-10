from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def yelp_search(
    query: Annotated[str, "The business search query"],
    location: Annotated[str, "Location to search in"],
    price_level: Annotated[str, "Price level filter"] = None,
    sort_by: Annotated[str, "Sort order for results"] = None,
    categories: Annotated[list, "Business categories to filter"] = None,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Yelp search using SerpAPI and returns business listings.

    Args:
        query (str): The business search query.
            Example: "sushi restaurants"
        location (str): Location to search in.
            Example: "San Francisco, CA"
        price_level (str, optional): Price level filter.
            Options: ["$", "$$", "$$$", "$$$$"]
            Example: "$$"
        sort_by (str, optional): Sort order for results.
            Options: ["best_match", "rating", "review_count", "distance"]
            Example: "rating"
        categories (list, optional): Business categories to filter.
            Options: ["restaurants", "bars", "coffee", "shopping", "beautysvc",
                     "health", "hotels", "automotive", "nightlife", "active"]
            Example: ["restaurants", "bars"]

    """
    print("////////////////////////////////////// Yelp search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {
        "engine": "yelp",
        "find_desc": query,
        "find_loc": location,
        "api_key": api_key,
    }

    if price_level:
        params["price"] = len(price_level)
    if sort_by:
        params["sort_by"] = sort_by
    if categories:
        params["term"] = f"{query} {' '.join(categories)}"

    print("Request parameters:", params)

    response = requests.get("https://serpapi.com/search", params=params)
    print("Response status:", response.status_code)

    try:
        results = response.json()
        print("Raw API response:", results)

        if "error" in results:
            print(f"API Error: {results['error']}")

        if "search_information" in results:
            print(f"Search Info: {results['search_information']}")

    except Exception as e:
        print("Error parsing JSON:", str(e))
        return str([])

    formatted_results = []
    if "organic_results" in results:
        for result in results["organic_results"]:
            formatted_result = {
                "name": result.get("title", ""),
                "rating": {
                    "rating": result.get("rating", ""),
                    "review_count": result.get("reviews", ""),
                    "price_level": result.get("price_range", ""),
                },
                "location": {
                    "address": result.get("address", ""),
                },
                "contact": {
                    "phone": result.get("phone", ""),
                },
                "categories": result.get("categories", []),
            }
            formatted_results.append(formatted_result)

    return str(formatted_results)


# Example usage
if __name__ == "__main__":
    print("\nExample Yelp Search:")
    print(
        yelp_search(
            query="sushi restaurants",
            location="San Francisco, CA",
            price_level="$$",
            sort_by="rating",
            categories=["restaurants", "sushi"],
        )
    )
