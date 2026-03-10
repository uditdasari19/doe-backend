import requests
from auth_utils import fetch_third_party_credentials

BASE_URL = "https://gitlab.com/api/v4"


def list_repository_commits(user_id, project_id, ref_name=None, since=None, until=None, path=None, author=None,
                            all_commits=False, with_stats=False, first_parent=False, order='default', trailers=False):
    """
    Retrieves a list of commits from a project repository on GitLab.

    Args:
        user_id (str): The user ID to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project.
        ref_name (str, optional): The name of a branch, tag, or revision range. Defaults to the default branch.
        since (str, optional): Fetch commits since a specific date (ISO 8601 format).
        until (str, optional): Fetch commits until a specific date (ISO 8601 format).
        path (str, optional): Only commits affecting the specified file path.
        author (str, optional): Search commits by the commit author.
        all_commits (bool, optional): Whether to retrieve every commit in the repository. Defaults to False.
        with_stats (bool, optional): Whether to include stats about each commit.
        first_parent (bool, optional): Whether to follow only the first parent commit for merge commits.
        order (str, optional): The order of commits. Can be 'default' or 'topo'. Defaults to 'default'.
        trailers (bool, optional): Whether to parse and include Git trailers for each commit.

    Returns:
        dict: A dictionary containing the response details. Includes error information if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    params = {}
    if ref_name:
        params["ref_name"] = ref_name
    if since:
        params["since"] = since
    if until:
        params["until"] = until
    if path:
        params["path"] = path
    if author:
        params["author"] = author
    if all_commits:
        params["all"] = "true"
    if with_stats:
        params["with_stats"] = "true"
    if first_parent:
        params["first_parent"] = "true"
    if order:
        params["order"] = order
    if trailers:
        params["trailers"] = "true"

    try:
        response = requests.get(
            f"{BASE_URL}/projects/{project_id}/repository/commits",
            headers=headers,
            params=params
        )

        if response.status_code == 200:
            return {
                "success": True,
                "message": f"Commits for project '{project_id}' retrieved successfully.",
                "commits": response.json()
            }
        else:
            return {
                "success": False,
                "message": f"Error fetching commits for project '{project_id}': {response.text}"
            }

    except Exception as e:
        return {
            "success": False,
            "message": f"Exception occurred while fetching commits: {str(e)}"
        }


def create_commit_with_multiple_files(user_id, project_id, branch, commit_message, actions, start_branch=None,
                                      start_sha=None, start_project=None, author_name=None, author_email=None,
                                      stats=True, force=False):
    """
    Creates a commit with multiple file actions in a project repository on GitLab.

    Args:
        user_id (str): The user ID to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project.
        branch (str): The name of the branch to commit into.
        commit_message (str): The commit message.
        actions (list): A list of action dictionaries describing the changes to commit (e.g., create, update, delete).
        start_branch (str, optional): The branch to start a new branch from (for new branch creation).
        start_sha (str, optional): The commit SHA to start the new branch from (for new branch creation).
        start_project (str, optional): The project ID or URL-encoded path to start the new branch from.
        author_name (str, optional): The name of the commit author.
        author_email (str, optional): The email address of the commit author.
        stats (bool, optional): Whether to include commit stats (default is True).
        force (bool, optional): Whether to force overwrite the target branch (default is False).

    Returns:
        dict: A dictionary containing the response details. Includes error information if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    data = {
        "branch": branch,
        "commit_message": commit_message,
        "actions": actions,
        "start_branch": start_branch,
        "start_sha": start_sha,
        "start_project": start_project,
        "author_name": author_name,
        "author_email": author_email,
        "stats": stats,
        "force": force
    }

    data = {key: value for key, value in data.items() if value is not None}

    try:
        response = requests.post(
            f"{BASE_URL}/projects/{project_id}/repository/commits",
            headers=headers,
            json=data
        )

        if response.status_code == 201:
            return {
                "success": True,
                "message": f"Commit created successfully in project '{project_id}'.",
                "commit": response.json()
            }
        else:
            return {
                "success": False,
                "message": f"Error creating commit for project '{project_id}': {response.text}"
            }

    except Exception as e:
        return {
            "success": False,
            "message": f"Exception occurred while creating commit: {str(e)}"
        }


def revert_commit(user_id, project_id, sha, branch, dry_run=False):
    """
    Reverts a commit in a given branch on GitLab.

    Args:
        user_id (str): The user ID to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project.
        sha (str): The commit SHA to revert.
        branch (str): The target branch to revert the commit into.
        dry_run (bool, optional): If True, doesn't commit the changes but checks if revert is possible (default is False).

    Returns:
        dict: A dictionary containing the response details, including any error information if the revert fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    data = {
        "branch": branch,
        "dry_run": dry_run
    }

    try:
        response = requests.post(
            f"{BASE_URL}/projects/{project_id}/repository/commits/{sha}/revert",
            headers=headers,
            data=data
        )

        if response.status_code == 200:
            if dry_run:
                return {
                    "success": True,
                    "message": f"Revert checked successfully for commit {sha} on branch {branch}.",
                    "dry_run": "success"
                }
            return {
                "success": True,
                "message": f"Commit {sha} reverted successfully in branch '{branch}'.",
                "reverted_commit": response.json()
            }
        else:
            return {
                "success": False,
                "message": f"Error reverting commit {sha} in branch {branch}: {response.text}",
                "error_code": response.json().get("error_code")
            }

    except Exception as e:
        return {
            "success": False,
            "message": f"Exception occurred while reverting commit: {str(e)}"
        }


def get_commit_diff(user_id, project_id, sha, unidiff=False):
    """
    Retrieves the diff of a commit in a project on GitLab.

    Args:
        user_id (str): The user ID to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project.
        sha (str): The commit SHA or name of a repository branch or tag.
        unidiff (bool, optional): Whether to return the diff in unified diff format (default is False).

    Returns:
        dict: A dictionary containing the diff response, or error details if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    params = {"unidiff": unidiff} if unidiff else {}

    try:
        response = requests.get(
            f"{BASE_URL}/projects/{project_id}/repository/commits/{sha}/diff",
            headers=headers,
            params=params
        )

        if response.status_code == 200:
            return {
                "success": True,
                "message": f"Diff for commit {sha} retrieved successfully.",
                "diff": response.json()
            }
        else:
            return {
                "success": False,
                "message": f"Error fetching diff for commit {sha}: {response.text}"
            }

    except Exception as e:
        return {
            "success": False,
            "message": f"Exception occurred while fetching diff: {str(e)}"
        }


def get_commit_comments(user_id, project_id, sha):
    """
    Retrieves the comments of a commit in a project on GitLab.

    Args:
        user_id (str): The user ID to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project.
        sha (str): The commit SHA or name of a repository branch or tag.

    Returns:
        dict: A dictionary containing the comments or error details if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    try:
        response = requests.get(
            f"{BASE_URL}/projects/{project_id}/repository/commits/{sha}/comments",
            headers=headers
        )

        if response.status_code == 200:
            return {
                "success": True,
                "message": f"Comments for commit {sha} retrieved successfully.",
                "comments": response.json()
            }
        else:
            return {
                "success": False,
                "message": f"Error fetching comments for commit {sha}: {response.text}"
            }

    except Exception as e:
        return {
            "success": False,
            "message": f"Exception occurred while fetching comments: {str(e)}"
        }
