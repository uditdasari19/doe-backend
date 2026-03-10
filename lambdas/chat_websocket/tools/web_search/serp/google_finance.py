from typing import Annotated, Dict, Any
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
import json


@tool
def google_finance_search(
    symbol: Annotated[
        str, "The stock symbol to search for (e.g., 'AAPL', 'MSFT', 'GOOGL')"
    ],
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Finance search using SerpAPI and returns financial data for a given stock symbol.

    Args:
        symbol (str): The stock symbol to search for (e.g., 'AAPL', 'MSFT', 'GOOGL')
    
    Returns:
        str: A JSON string containing the following information:
            - Stock data (name, symbol, price, currency, price movement)
            - Market indices (Dow Jones, S&P 500, Nasdaq)
            - Latest news (if available)

    Example Request:
        google_finance_search("AAPL")

    Notes:
        - Market indices are limited to the top 3 US indices
        - News data may not always be available
        - Price movements are shown as percentage changes
    """
    print("////////////////////////////////////// Google finance search", symbol)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {"engine": "google_finance", "q": symbol, "api_key": api_key, "hl": "en"}

    try:
        response = requests.get("https://serpapi.com/search", params=params)
        response.raise_for_status()
        results = response.json()

        formatted_results = {"stock": {}, "market_indices": {}, "latest_news": None}

        # Look for the stock in discover_more section
        if "discover_more" in results and results["discover_more"]:
            items = results["discover_more"][0].get("items", [])
            for item in items:
                if item.get("stock") == f"{symbol}:NASDAQ":
                    formatted_results["stock"] = {
                        "name": item.get("name", "N/A"),
                        "symbol": symbol,
                        "price": item.get("price", "N/A"),
                        "currency": item.get("currency", "$"),
                        "change": f"{item.get('price_movement', {}).get('percentage', 'N/A')}% {item.get('price_movement', {}).get('movement', 'N/A')}",
                    }
                    break

        # Add market indices (top 500 only)
        if "markets" in results and "us" in results["markets"]:
            for index in results["markets"]["us"][:500]:
                formatted_results["market_indices"][index["name"]] = {
                    "price": index["price"],
                    "change": f"{index['price_movement']['percentage']}% {index['price_movement']['movement']}",
                }

        # Add latest news if available
        if "news" in results:
            formatted_results["latest_news"] = {
                "title": results["news"].get("snippet", "N/A"),
                "source": results["news"].get("source", "N/A"),
                "date": results["news"].get("date", "N/A"),
            }

        return json.dumps(formatted_results, indent=2)

    except requests.exceptions.RequestException as e:
        return f"API Request Error: {str(e)}"
    except json.JSONDecodeError as e:
        return f"JSON Parsing Error: {str(e)}"
    except Exception as e:
        return f"Unexpected Error: {str(e)}"


# Example usage
if __name__ == "__main__":
    print("\nExample Google Finance Search:")
    result = google_finance_search("AAPL")
    print(result)
