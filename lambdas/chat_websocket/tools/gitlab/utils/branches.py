import requests
from auth_utils import fetch_third_party_credentials

BASE_URL = "https://gitlab.com/api/v4"


def list_repository_branches(user_id, project_id, search=None, regex=None):
    """
    Retrieves a list of repository branches from a project on GitLab.

    Args:
        user_id (str): The user ID to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project.
        search (str, optional): A search term to filter branch names (supports ^term for beginning match and term$ for end match).
        regex (str, optional): A regular expression to match branch names.

    Returns:
        dict: A dictionary containing the response details. Includes error information if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    params = {}
    if search:
        params["search"] = search
    if regex:
        params["regex"] = regex

    try:
        response = requests.get(
            f"{BASE_URL}/projects/{project_id}/repository/branches",
            headers=headers,
            params=params
        )

        if response.status_code == 200:
            return {
                "success": True,
                "message": f"Branches for project '{project_id}' retrieved successfully.",
                "branches": response.json()
            }
        else:
            return {
                "success": False,
                "message": f"Error fetching branches for project '{project_id}': {response.text}"
            }

    except Exception as e:
        return {
            "success": False,
            "message": f"Exception occurred while fetching branches: {str(e)}"
        }


def get_repository_branch(user_id, project_id, branch_name):
    """
    Retrieves details of a specific repository branch from a project on GitLab.

    Args:
        user_id (str): The user ID to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project.
        branch_name (str): The name of the branch to retrieve.

    Returns:
        dict: A dictionary containing the response details. Includes error information if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    try:
        response = requests.get(
            f"{BASE_URL}/projects/{project_id}/repository/branches/{branch_name}",
            headers=headers
        )

        if response.status_code == 200:
            return {
                "success": True,
                "message": f"Branch '{branch_name}' for project '{project_id}' retrieved successfully.",
                "branch": response.json()
            }
        else:
            return {
                "success": False,
                "message": f"Error fetching branch '{branch_name}' for project '{project_id}': {response.text}"
            }

    except Exception as e:
        return {
            "success": False,
            "message": f"Exception occurred while fetching branch: {str(e)}"
        }


def create_repository_branch(user_id, project_id, branch_name, ref):
    """
    Creates a new branch in a project repository on GitLab.

    Args:
        user_id (str): The user ID to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project.
        branch_name (str): The name of the new branch to create.
        ref (str): The name of the branch or commit SHA to create the new branch from.

    Returns:
        dict: A dictionary containing the response details. Includes error information if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    data = {
        "branch": branch_name,
        "ref": ref
    }

    try:
        response = requests.post(
            f"{BASE_URL}/projects/{project_id}/repository/branches",
            headers=headers,
            data=data
        )

        if response.status_code == 201:
            return {
                "success": True,
                "message": f"Branch '{branch_name}' created successfully in project '{project_id}'.",
                "branch": response.json()
            }
        else:
            return {
                "success": False,
                "message": f"Error creating branch '{branch_name}' in project '{project_id}': {response.text}"
            }

    except Exception as e:
        return {
            "success": False,
            "message": f"Exception occurred while creating branch: {str(e)}"
        }


def delete_repository_branch(user_id, project_id, branch_name):
    """
    Deletes a branch from a project repository on GitLab.

    Args:
        user_id (str): The user ID to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project.
        branch_name (str): The name of the branch to delete.

    Returns:
        dict: A dictionary containing the response details. Includes error information if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    try:
        response = requests.delete(
            f"{BASE_URL}/projects/{project_id}/repository/branches/{branch_name}",
            headers=headers
        )

        if response.status_code == 204:
            return {
                "success": True,
                "message": f"Branch '{branch_name}' deleted successfully from project '{project_id}'."
            }
        else:
            return {
                "success": False,
                "message": f"Error deleting branch '{branch_name}' from project '{project_id}': {response.text}"
            }

    except Exception as e:
        return {
            "success": False,
            "message": f"Exception occurred while deleting branch: {str(e)}"
        }


def delete_merged_branches(user_id, project_id):
    """
    Deletes all branches that have been merged into the project's default branch.
    Protected branches will not be deleted.

    Args:
        user_id (str): The user ID to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project.

    Returns:
        dict: A dictionary containing the response details. Includes error information if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    try:
        response = requests.delete(
            f"{BASE_URL}/projects/{project_id}/repository/merged_branches",
            headers=headers
        )

        if response.status_code == 204:
            return {
                "success": True,
                "message": f"All merged branches (except protected ones) deleted from project '{project_id}'."
            }
        else:
            return {
                "success": False,
                "message": f"Error deleting merged branches from project '{project_id}': {response.text}"
            }

    except Exception as e:
        return {
            "success": False,
            "message": f"Exception occurred while deleting merged branches: {str(e)}"
        }
