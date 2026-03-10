from apify_client import ApifyClient
from langchain.tools import tool
import os
from typing_extensions import Annotated
from langchain.schema.runnable import RunnableConfig
# Get your Apify API token from environment variables
API_TOKEN = os.environ["APIFY_API_TOKEN"]

# Initialize Apify client with the API token
client = ApifyClient(API_TOKEN)

@tool
def fetch_greenhouse_jobs(
    content_focus: str,
    companies: list = ["affirm", "okta"],
    position_titles: list = None,
    max_jobs: int = 10,
    openai_api_key: str = None,
    config: RunnableConfig = None,
) -> list:
    """
    Fetches job postings from Greenhouse using the Apify Greenhouse scraper.
    
    Args:
        content_focus: IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field.

            Format: "show [explicitly list all fields needed] with [number of] [media type]"

            Examples:
            - "show job title, location, description, and qualifications with 3 charts"
            - "show company name, salary range, and job responsibilities with 2 images"
        companies: A list of company names (in lowercase, without spaces) to scrape jobs for (default is ["affirm", "okta"]).
        position_titles: A list of job titles or keywords to filter the job postings by (optional).
        max_jobs: Maximum number of jobs to scrape for each company (default is 10).
        openai_api_key: OpenAI API key for salary range extraction (optional).
        
    Returns:
        A list containing enriched job postings tailored to the content_focus.
    """
    print("////////////////////////////////////// Greenhouse scraper initiated")
    print(f"Companies: {companies}, Position Titles: {position_titles}, Max Jobs: {max_jobs}")
    
    # Prepare the input for the Greenhouse scraper actor
    run_input = {
        "companies": companies,
        "position_titles": position_titles or [],
        "max_jobs": max_jobs,
        "openai_api_key": openai_api_key,
    }
    
    print("Fetching Greenhouse job postings...")
    run = client.actor("dlandberg/greenhouse").call(run_input=run_input)

    response = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        response.append(item)
        if len(response) >= max_jobs * len(companies):  # Stop fetching after reaching the max results
            break

    # Enrich the response with multimodal context
    return response
