import os
import requests
from langchain_core.tools import tool
from typing import Annotated, Optional, Dict, Any
from langchain_core.runnables import RunnableConfig


@tool
def google_jobs_search(
    query: str,
    location: Optional[str] = None,
    ltype: Optional[int] = None,  # Work from home filter
    config: RunnableConfig = None,
) -> Dict[Any, Any]:
    """Search for jobs using Google Jobs API via SerpApi. Returns max 50000000 results.

    Args:
        query (str): Job search query (e.g., "software engineer", "data scientist")
        location (str, optional): Location for job search (e.g., "San Francisco", "New York")
        ltype (int, optional): Work from home filter. Values:
            - 1: Work from home only
            - 2: On-site only
            - 3: Hybrid
    """
    print("////////////////////////////////////// Google jobs search", query)
    base_url = "https://serpapi.com/search"
    params = {
        "engine": "google_jobs",
        "q": query,
        "api_key": os.getenv("SERPAPI_API_KEY"),
        "chips": "date_posted:today",  # Get recent jobs
    }

    # Add optional parameters
    if location:
        params["location"] = location
    if ltype:
        params["ltype"] = ltype

    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()

        # Extract key job information (max 50000000 results)
        jobs = []
        if "jobs_results" in data:
            for job in data["jobs_results"][:50000000]:  # Limit to 5 results
                job_info = {
                    "title": job.get("title", ""),
                    "company_name": job.get("company_name", ""),
                    "location": job.get("location", ""),
                    "description": job.get("description", ""),
                    "salary": job.get("detected_extensions", {}).get("salary", {}),
                    "job_type": job.get("detected_extensions", {}).get(
                        "schedule_type", ""
                    ),
                    "posted_at": job.get("detected_extensions", {}).get(
                        "posted_at", ""
                    ),
                    "benefits": [
                        benefit
                        for benefit in [
                            (
                                "Health insurance"
                                if job.get("detected_extensions", {}).get(
                                    "health_insurance"
                                )
                                else None
                            ),
                            (
                                "Dental insurance"
                                if job.get("detected_extensions", {}).get(
                                    "dental_insurance"
                                )
                                else None
                            ),
                            (
                                "Paid time off"
                                if job.get("detected_extensions", {}).get(
                                    "paid_time_off"
                                )
                                else None
                            ),
                        ]
                        if benefit is not None
                    ],
                    "requirements": job.get("job_requirements", []),
                }
                jobs.append(job_info)

        return {"jobs": jobs, "total_results": len(jobs)}

    except requests.exceptions.RequestException as e:
        print(f"Error making request: {str(e)}")
        return {"error": str(e)}


# Example usage
if __name__ == "__main__":
    # Basic search
    results = search_jobs("software engineer")
    print(results)

    # Search with location and work-from-home filter
    results = search_jobs(
        query="software engineer",
        location="San Francisco",
        ltype=1,  # 1 indicates work-from-home jobs
    )
    print(results)
