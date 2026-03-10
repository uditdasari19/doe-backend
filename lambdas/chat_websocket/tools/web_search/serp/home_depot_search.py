from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig

@tool
def home_depot_search(
    query: Annotated[str, "The product search query"],
    min_price: Annotated[float, "Minimum price filter"] = None,
    max_price: Annotated[float, "Maximum price filter"] = None,
    in_stock: Annotated[bool, "Filter for in-stock items only"] = False,
    store_id: Annotated[str, "Specific store location ID"] = None,
    sort_by: Annotated[str, "Sort order for results"] = None,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Home Depot search using SerpAPI and returns product listings.

    Args:
        query (str): The product search query.
            Example: "cordless drill"
        min_price (float, optional): Minimum price filter.
            Example: 50.0
        max_price (float, optional): Maximum price filter.
            Example: 200.0
        in_stock (bool, optional): Filter for in-stock items only.
            Example: True
        store_id (str, optional): Specific store location ID.
            Example: "121"
        sort_by (str, optional): Sort order for results.
            Options: ["best_match", "price_low", "price_high", "top_rated", "best_sellers"]
            Example: "price_low"
    """
    print("////////////////////////////////////// Home depot search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        return "Error: SERPAPI_API_KEY environment variable not set"

    # Base parameters
    params = {
        "engine": "home_depot",
        "api_key": api_key,
        "q": query
    }

    # Add optional parameters
    if store_id:
        params["store_id"] = store_id
    
    if sort_by:
        # Convert friendly names to API parameters
        sort_mapping = {
            "best_match": None,  # Default sorting
            "price_low": "price_low_to_high",
            "price_high": "price_high_to_low",
            "top_rated": "top_rated",
            "best_sellers": "top_sellers"
        }
        if sort_by in sort_mapping:
            params["hd_sort"] = sort_mapping[sort_by]

    # Add price filters
    if min_price is not None:
        params["lowerbound"] = min_price
    if max_price is not None:
        params["upperbound"] = max_price

    # Add in-stock filter
    if in_stock:
        params["hd_filter_tokens"] = "bwo5s"  # Hide unavailable products

    try:
        response = requests.get("https://serpapi.com/search", params=params)
        response.raise_for_status()
        results = response.json()

        # Format the response
        formatted_results = []
        if "products" in results:
            for product in results["products"]:
                formatted_product = {
                    "title": product.get("title", ""),
                    "price": product.get("price", 0.0),
                    "rating": product.get("rating", 0.0),
                    "reviews": product.get("reviews", 0),
                    "model_number": product.get("model_number", ""),
                    "brand": product.get("brand", ""),
                    "link": product.get("link", ""),
                    "thumbnail": product.get("thumbnails", [[]])[0][0] if product.get("thumbnails") else "",
                    "delivery": product.get("delivery", {}),
                    "pickup": product.get("pickup", {})
                }
                
                # Add optional price information
                if "price_was" in product:
                    formatted_product["original_price"] = product["price_was"]
                if "price_saving" in product:
                    formatted_product["savings"] = product["price_saving"]
                if "percentage_off" in product:
                    formatted_product["discount"] = product["percentage_off"]

                formatted_results.append(formatted_product)

        return str(formatted_results)

    except requests.RequestException as e:
        return f"Error making request: {str(e)}"
    except Exception as e:
        return f"Error processing results: {str(e)}"

if __name__ == "__main__":
    print("\nExample Home Depot Search:")
    # Test with a simple search
    result = home_depot_search(
        query="cordless drill",
        min_price=50,
        max_price=200,
        sort_by="price_low",
        in_stock=True
    )
    print(result) 