from typing import Optional, Dict, Union
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gitlab.utils.projects import get_single_project


@tool
def get_single_project_tool(
    user_id: str,
    project_id: Union[str, int],
    license: bool = False,
    statistics: bool = False,
    with_custom_attributes: bool = False,
    config: RunnableConfig = None,
) -> Dict[str, Optional[Union[str, Dict[str, Union[str, int, dict]]]]]:
    """
    Fetch details of a specific GitLab project using the get_single_project function.

    Args:
        user_id (str): The user ID to retrieve GitLab credentials.
        project_id (str/int): The ID or URL-encoded path of the project.
        license (bool): Whether to include license data of the project.
        statistics (bool): Whether to include project statistics.
        with_custom_attributes (bool): Whether to include custom attributes.

    Returns:
        dict: A dictionary containing the project data with the following keys:
            - status (str): The status of the operation ("success" or "error").
            - project_data (dict, optional): Project information if successful.
            - error (str, optional): An error message if the operation failed.
    """
    print(f"Fetching project details for project_id: {project_id} with user: {user_id}")
    try:
        result = get_single_project(
            user_id=user_id,
            project_id=project_id,
            license=license,
            statistics=statistics,
            with_custom_attributes=with_custom_attributes,
        )

        if "error" in result:
            return {
                "status": "error",
                "error": result.get("message", "Unknown error occurred."),
                "status_code": result.get("status_code"),
            }

        return {"status": "success", "project_data": result}

    except Exception as e:
        return {
            "status": "error",
            "error": f"Failed to fetch project details: {str(e)}",
        }
