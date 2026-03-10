from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def google_product_search(
    query: Annotated[str, "The product search query"],
    min_price: Annotated[float, "Minimum price filter"] = None,
    max_price: Annotated[float, "Maximum price filter"] = None,
    condition: Annotated[str, "Product condition"] = None,
    brand: Annotated[list, "Brand filters"] = None,
    merchant: Annotated[list, "Merchant filters"] = None,
    sort_by: Annotated[str, "Sort order"] = None,
    include_reviews: Annotated[bool, "Include product reviews"] = True,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Product search using SerpAPI and returns product listings.

    Args:
        query (str): The product search query.
            Example: "iphone 13 pro"
        min_price (float, optional): Minimum price filter.
            Example: 800.00
        max_price (float, optional): Maximum price filter.
            Example: 1200.00
        condition (str, optional): Product condition filter.
            Options: ["new", "used", "refurbished"]
            Example: "new"
        brand (list, optional): List of brand filters.
            Example: ["Apple", "Samsung"]
        merchant (list, optional): List of merchant filters.
            Example: ["Amazon", "Best Buy"]
        sort_by (str, optional): Sort order for results.
            Options: ["price_low", "price_high", "rating", "relevance"]
            Example: "price_low"
        include_reviews (bool, optional): Include product reviews.
            Example: True

    """
    print("////////////////////////////////////// Google product search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {
        "engine": "google_shopping",
        "q": query,
        "api_key": api_key,
        "gl": "us",
        "hl": "en",
    }

    if min_price:
        params["price_low"] = min_price
    if max_price:
        params["price_high"] = max_price
    if condition:
        params["condition"] = condition
    if brand:
        params["brand"] = ",".join(brand)
    if merchant:
        params["store"] = ",".join(merchant)
    if sort_by:
        params["sort"] = sort_by
    if not include_reviews:
        params["no_reviews"] = "true"

    response = requests.get("https://serpapi.com/search", params=params)
    results = response.json()

    formatted_results = []
    if "shopping_results" in results:
        for product in results["shopping_results"]:
            formatted_product = {
                "basic_info": {
                    "title": product.get("title", ""),
                    "subtitle": product.get("snippet", ""),
                    "brand": product.get("brand", ""),
                    "category": product.get("category", ""),
                },
                "pricing": {
                    "current_price": product.get("price", 0),
                    "original_price": product.get("original_price", 0),
                    "currency": "USD",
                },
                "merchants": [
                    {
                        "name": product.get("source", ""),
                        "price": product.get("price", 0),
                        "condition": product.get("condition", ""),
                        "shipping": product.get("shipping", ""),
                        "url": product.get("link", ""),
                    }
                ],
                "specifications": {},
                "ratings": {
                    "average": product.get("rating", 0),
                    "count": product.get("reviews", 0),
                },
                "images": [{"url": product.get("thumbnail", ""), "type": "main"}],
            }
            formatted_results.append(formatted_product)

    return str(formatted_results)


# Example usage
if __name__ == "__main__":
    print("\nExample Google Product Search:")
    print(
        google_product_search(
            query="iphone 13 pro",
            min_price=800.00,
            max_price=1200.00,
            condition="new",
            brand=["Apple"],
            merchant=["Best Buy", "Amazon"],
            sort_by="price_low",
            include_reviews=True,
        )
    )
