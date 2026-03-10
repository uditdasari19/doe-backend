import requests
from typing import Any, Dict
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig


@tool
def get_allow_list_tool(token: str, config: RunnableConfig = None) -> Dict[str, Any]:
    """
    Fetch the allow list of IP blocks and ASNs from the enterprise configuration.

    Args:
        token (str): The session token (xoxc- or xoxp-) with appropriate permissions.
    Returns:
        Dict[str, Any]: The response from the Slack API containing the allow list or error details.
    """
    url = "https://slack.com/api/admin.audit.anomaly.allow.getItem"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {"token": token}

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
