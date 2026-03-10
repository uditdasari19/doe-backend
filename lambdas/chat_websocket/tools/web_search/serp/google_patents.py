from typing import Annotated
import os
import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def google_patents_search(
    query: Annotated[str, "The patent search query"],
    year_start: Annotated[int, "Start year for patents"] = None,
    year_end: Annotated[int, "End year for patents"] = None,
    patent_status: Annotated[str, "Status of the patent"] = None,
    patent_type: Annotated[str, "Type of patent"] = None,
    assignee: Annotated[str, "Patent assignee/company"] = None,
    config: RunnableConfig = None,
) -> str:
    """
    Performs a Google Patents search using SerpAPI and returns patent information.

    Args:
        query (str): The patent search query.
            Example: "autonomous vehicle navigation system"
        year_start (int, optional): Start year for filtering patents.
            Example: 2015
        year_end (int, optional): End year for filtering patents.
            Example: 2024
        patent_status (str, optional): Status of the patent.
            Options: ["active", "expired", "pending", "granted", "application"]
            Example: "granted"
        patent_type (str, optional): Type of patent.
            Options: ["utility", "design", "plant", "reissue"]
            Example: "utility"
        assignee (str, optional): Company or organization assigned the patent.
            Example: "Tesla, Inc."
    """
    print("////////////////////////////////////// Google patents search", query)
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise ValueError("SERPAPI_API_KEY environment variable is not set")

    # Base parameters
    params = {
        "engine": "google_patents",
        "api_key": api_key,
        "q": query,
    }

    # Add date filters if provided
    if year_start:
        params["after"] = f"publication:{year_start}0101"  # Format: YYYYMMDD
    if year_end:
        params["before"] = f"publication:{year_end}1231"  # Format: YYYYMMDD

    # Map status parameter
    if patent_status:
        status_map = {
            "active": "GRANT",
            "granted": "GRANT",
            "application": "APPLICATION",
            "pending": "APPLICATION",
        }
        if patent_status.lower() in status_map:
            params["status"] = status_map[patent_status.lower()]

    # Map type parameter
    if patent_type:
        type_map = {
            "utility": "PATENT",
            "design": "DESIGN",
            "plant": "PATENT",
            "reissue": "PATENT",
        }
        if patent_type.lower() in type_map:
            params["type"] = type_map[patent_type.lower()]

    # Add assignee if provided
    if assignee:
        params["assignee"] = assignee

    response = requests.get("https://serpapi.com/search", params=params)
    results = response.json()

    formatted_results = []
    if "organic_results" in results:
        for result in results["organic_results"]:
            formatted_result = {
                "title": result.get("title", ""),
                "patent_number": result.get("publication_number", ""),
                "filing_date": result.get("filing_date", ""),
                "publication_date": result.get("publication_date", ""),
                "inventors": [
                    result.get("inventor", "")
                ],  # API returns single inventor
                "assignee": result.get("assignee", ""),
                "abstract": result.get("snippet", ""),
                "status": (
                    "Active"
                    if result.get("country_status", {}).get("US") == "ACTIVE"
                    else "Inactive"
                ),
                "citations": [],  # Not provided in basic results
                "classification": {
                    "international": "",  # Not provided in basic results
                    "cooperative": "",  # Not provided in basic results
                },
            }
            formatted_results.append(formatted_result)

    return str(formatted_results)


# result = google_patents_search(
#     query="autonomous vehicle navigation system",
#     year_start=2015,
#     year_end=2024,
#     patent_status="granted",
#     patent_type="utility",
#     assignee="Tesla, Inc.",
# )
# print(result)
