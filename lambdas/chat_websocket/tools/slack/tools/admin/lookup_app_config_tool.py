import requests
from typing import Dict, Any, List
from langchain_core.tools import tool
from langchain.schema.runnable import RunnableConfig


@tool
def lookup_app_config_tool(
    token: str,
    app_ids: List[str],
    config: RunnableConfig = None
) -> Dict[str, Any]:
    """
    Look up the app config for connectors by their IDs.

    Args:
        token (str): The Slack API token with the required admin.apps:read scope.
        app_ids (List[str]): A list of app IDs to fetch configurations for.

    Returns:
        Dict[str, Any]: The response from the Slack API containing app configs or error details.
    """
    if not app_ids:
        return {"error": "app_ids is required and cannot be empty."}

    url = "https://slack.com/api/admin.apps.config.lookup"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {"app_ids": ",".join(app_ids)}

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}
