import os
import requests
import re
from langchain_core.tools import tool
from typing import Annotated
from langchain_core.runnables import RunnableConfig


@tool
def fetch_website_content_in_markdown(
    content_focus: Annotated[
        str,
        "What kind of links/content we're looking for, only the links/sub topics that are mentioned or are relevant to content_focus will be returned for further exploration",
    ],
    user_id: Annotated[str, "The user id of the user"],
    url: Annotated[str, "The URL of the website to scrape."],
    js_render: Annotated[bool, "Enable JavaScript rendering. Default: True."] = True,
    json_response: Annotated[
        bool, "Get response in JSON format. Default: True."
    ] = True,
    premium_proxy: Annotated[
        bool, "Use premium proxy for better scraping success. Default: True."
    ] = True,
    response_type: Annotated[
        str, "Type of response (markdown, json, or text). Default: markdown."
    ] = "html_simple",
    config: RunnableConfig = None,
) -> str:
    """
    Tool used only for scraping websites that are not covered by the Apify scraper tools.
    Fetch the content of a website using ZenRows API.
    This should be after almost every web search, to extract content and interpret site information.
    If a site contains subpages (indicated by backslashes, hastags, or subdomains) that are seen linked in the Markdown of the site, you can use them to navigate through the site and see all its pages.

    Args:
        content_focus (str): What kind of links/content we're looking for, only the links/sub topics that are mentioned or are relevant to content_focus will be returned for further exploration
        user_id (str): The user id of the user.
        url (str): The URL of the website to scrape.
        js_render (bool, optional): Enable JavaScript rendering. Default is True.
        json_response (bool, optional): Get response in JSON format. Default is True.
        premium_proxy (bool, optional): Use premium proxy. Default is True.
        response_type (str, optional): Type of response ('markdown', 'json', or 'text'). Default is 'markdown'.

    Returns:
        str: A summary of the content of the website, with exploration options that are relevant to content_focus.
    """
    print(f"Fetching content from {url} using ZenRows...")
    apikey = os.getenv("ZENROWS_API_KEY")
    if not apikey:
        return "Error: ZENROWS_API_KEY environment variable is not set"

    try:
        params = {
            "url": url,
            "apikey": apikey,
            "js_render": str(js_render).lower(),
            "premium_proxy": str(premium_proxy).lower(),
            "response_type": "markdown",
            "wait": 10000,
        }
        response = requests.get(
            "https://api.zenrows.com/v1/", params=params, timeout=30
        )
        response.raise_for_status()  # Raises an HTTPError for bad responses
        return response.text
    except requests.exceptions.ConnectionError:
        return f"Error: Unable to connect to ZenRows API while fetching {url}"
    except requests.exceptions.RequestException as e:
        return f"Error fetching content: {str(e)}"
