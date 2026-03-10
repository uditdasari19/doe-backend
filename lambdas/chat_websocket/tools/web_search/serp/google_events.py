from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def google_events_search(
    query: Annotated[str, "The events search query"],
    location: Annotated[str, "Location for events"] = None,
    date_range: Annotated[str, "Date range for events"] = None,
    category: Annotated[str, "Event category"] = None,
    price: Annotated[str, "Price filter"] = None,
    sort_by: Annotated[str, "Sort order for results"] = None,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Events search using SerpAPI and returns event listings.

    Args:
        query (str): The events search query.
            Example: "music festivals"
        location (str, optional): Location for events.
            Example: "Austin, TX"
        date_range (str, optional): Date range for events.
            Options: ["today", "tomorrow", "this_weekend", "this_week",
                     "next_week", "this_month", "next_month"]
            Example: "this_weekend"
        category (str, optional): Event category filter.
            Options: ["music", "sports", "arts", "food", "business",
                     "family", "film", "science", "tech", "other"]
            Example: "music"
        price (str, optional): Price filter.
            Options: ["free", "paid", "all"]
            Example: "free"
        sort_by (str, optional): Sort order for results.
            Options: ["date", "relevance", "distance"]
            Example: "date"
    """
    print("////////////////////////////////////// Google events search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {
        "engine": "google_events",
        "q": query,
        "api_key": api_key,
    }

    if location:
        params["location"] = location
    if date_range:
        params["date"] = date_range
    if category:
        params["category"] = category
    if price:
        params["price"] = price
    if sort_by:
        params["sort"] = sort_by

    response = requests.get("https://serpapi.com/search", params=params)
    results = response.json()

    formatted_results = []
    if "events_results" in results:
        for result in results["events_results"]:
            formatted_result = {
                "title": result.get("title", ""),
                "date": {
                    "start": result.get("date", {}).get("start"),
                    "end": result.get("date", {}).get("end"),
                    "time": result.get("date", {}).get("time"),
                },
                "location": {
                    "venue": result.get("venue", {}).get("name"),
                    "address": result.get("venue", {}).get("address"),
                    "city": result.get("venue", {}).get("city"),
                    "state": result.get("venue", {}).get("state"),
                    "zip": result.get("venue", {}).get("zip"),
                },
                "description": result.get("description", ""),
                "price": {
                    "range": result.get("price", {}).get("range"),
                    "type": result.get("price", {}).get("type"),
                    "currency": result.get("price", {}).get("currency"),
                },
                "organizer": {
                    "name": result.get("organizer", {}).get("name"),
                    "website": result.get("organizer", {}).get("website"),
                },
                "categories": result.get("categories", []),
                "images": result.get("images", []),
                "tickets": {
                    "status": result.get("tickets", {}).get("status"),
                    "url": result.get("tickets", {}).get("url"),
                },
            }
            formatted_results.append(formatted_result)

    return str(formatted_results)


# Example usage
if __name__ == "__main__":
    print("\nExample Google Events Search:")
    print(
        google_events_search(
            query="music festivals",
            location="Austin, TX",
            date_range="this_month",
            category="music",
            price="paid",
            sort_by="date",
        )
    )
