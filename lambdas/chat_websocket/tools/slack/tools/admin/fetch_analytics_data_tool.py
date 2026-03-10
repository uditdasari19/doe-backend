import requests
import gzip
import json
from typing import Dict, Any
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def fetch_analytics_data_tool(
    token: str,
    analytics_type: str,
    date: str = None,
    metadata_only: bool = False,
    config: RunnableConfig = None,
) -> Dict[str, Any]:
    """
    Fetch analytics data from Slack's admin.analytics.getFile API.

    Args:
        token (str): Authentication token with the required admin.analytics:read scope.
        analytics_type (str): The type of analytics to retrieve, such as 'member' or 'public_channel'.
        date (str, optional): The date for which analytics data is requested, in 'YYYY-MM-DD' format. Required unless metadata_only is set to True.
        metadata_only (bool, optional): If set to True, retrieves metadata only for public channel analytics. Defaults to False.

    Returns:
        Dict[str, Any]: The decompressed and parsed analytics data or error details.
    """
    url = "https://slack.com/api/admin.analytics.getFile"
    headers = {"Authorization": f"Bearer {token}"}
    params = {"type": analytics_type}

    if metadata_only:
        params["metadata_only"] = "true"
    elif date:
        params["date"] = date
    else:
        return {"error": "Date must be provided unless metadata_only is set to True."}

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()

        if response.headers.get(
            "Content-Encoding"
        ) == "gzip" or "application/gzip" in response.headers.get("Content-Type", ""):
            with gzip.GzipFile(fileobj=response.raw) as gzipped_file:
                data = gzipped_file.read()
                decompressed_data = data.decode("utf-8").splitlines()
                json_objects = [json.loads(line) for line in decompressed_data]
                return {"data": json_objects}
        else:
            return {"error": "Unexpected content encoding or type."}

    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
    except (gzip.BadGzipFile, json.JSONDecodeError) as e:
        return {"error": f"Data processing failed: {str(e)}"}
