from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def google_scholar_search(
    query: Annotated[str, "The academic search query"],
    year_start: Annotated[int, "Start year for publications"] = None,
    year_end: Annotated[int, "End year for publications"] = None,
    sort_by: Annotated[str, "Sort order for results"] = None,
    document_type: Annotated[str, "Type of academic document"] = None,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Scholar search using SerpAPI and returns academic publications.

    Args:
        query (str): The academic search query.
            Example: "machine learning neural networks"
        year_start (int, optional): Start year for filtering publications.
            Example: 2020
        year_end (int, optional): End year for filtering publications.
            Example: 2024
        sort_by (str, optional): Sort order for results.
            Options: ["date", "relevance", "citations"]
            Example: "citations"
        document_type (str, optional): Type of academic document.
            Options: ["article", "book", "thesis", "conference", "patent"]
            Example: "article"
    """
    print("////////////////////////////////////// Google scholar search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    params = {
        "engine": "google_scholar",
        "q": query,
        "api_key": api_key,
    }

    if year_start:
        params["as_ylo"] = year_start
    if year_end:
        params["as_yhi"] = year_end
    if sort_by:
        params["sort"] = sort_by
    if document_type:
        params["as_sdt"] = document_type

    response = requests.get("https://serpapi.com/search", params=params)
    results = response.json()

    formatted_results = []
    if "organic_results" in results:
        for result in results["organic_results"]:
            formatted_result = {
                "title": result.get("title", ""),
                "authors": result.get("authors", []),
                "publication": result.get("publication", ""),
                "year": result.get("year", ""),
                "citations": {
                    "count": result.get("cited_by", {}).get("total", 0),
                    "link": result.get("cited_by", {}).get("link", ""),
                },
                "abstract": result.get("snippet", ""),
                "pdf_link": result.get("pdf_link", ""),
                "doi": result.get("doi", ""),
            }
            formatted_results.append(formatted_result)

    return str(formatted_results)


# Example usage
if __name__ == "__main__":
    print("\nExample Google Scholar Search:")
    print(
        google_scholar_search(
            query="machine learning neural networks",
            year_start=2020,
            year_end=2024,
            sort_by="citations",
            document_type="article",
        )
    )
