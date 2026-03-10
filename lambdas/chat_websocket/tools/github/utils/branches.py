import requests
from auth_utils import fetch_third_party_credentials

OWNER_BRANCHES_URL = "https://api.github.com/repos/{owner}/{repo}/branches"


def list_repository_branches(user_id, owner, repo, protected=None, per_page=30, page=1):
    """
    List GitHub branches for a given repository.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - owner: The account owner of the repository.
    - repo: The name of the repository.
    - protected (optional): Whether to filter for protected branches (True or False).
      Default is None, which returns all branches.
    - per_page (optional): Number of results per page. Default is 30.
    - page (optional): Page number to fetch. Default is 1.

    Returns:
    - A dictionary with the status and a list of branches (name).
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json",
    }

    url = OWNER_BRANCHES_URL.format(owner=owner, repo=repo)
    params = {
        "protected": protected,
        "per_page": per_page,
        "page": page,
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        branches = response.json()
        return {
            "status": "success",
            "branches": [{"name": branch["name"]} for branch in branches],
        }
    else:
        response.raise_for_status()


def get_repository_branch(user_id, owner, repo, branch):
    """
    Get information about a specific branch in a GitHub repository.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - owner: The account owner of the repository.
    - repo: The name of the repository.
    - branch: The name of the branch to fetch.

    Returns:
    - A dictionary with the status and branch details (name, commit sha, etc.).
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json",
    }

    url = f"https://api.github.com/repos/{owner}/{repo}/branches/{branch}"

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        branch_data = response.json()
        return {
            "status": "success",
            "branch": {
                "name": branch_data["name"],
                "commit_sha": branch_data["commit"]["sha"],
                "commit_message": branch_data["commit"]["commit"]["message"],
                "commit_author": branch_data["commit"]["commit"]["author"],
            },
        }
    elif response.status_code == 404:
        return {
            "status": "error",
            "message": "Branch not found"
        }
    else:
        response.raise_for_status()


def rename_repository_branch(user_id, owner, repo, branch, new_name):
    """
    Rename a branch in a GitHub repository.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - owner: The account owner of the repository.
    - repo: The name of the repository.
    - branch: The name of the branch to rename.
    - new_name: The new name for the branch.

    Returns:
    - A dictionary with the status and updated branch name.
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json",
    }

    url = f"https://api.github.com/repos/{owner}/{repo}/branches/{branch}"

    data = {
        "new_name": new_name
    }

    response = requests.patch(url, headers=headers, json=data)

    if response.status_code == 201:
        return {
            "status": "success",
            "message": f"Branch '{branch}' renamed to '{new_name}'",
        }
    elif response.status_code == 403:
        return {
            "status": "error",
            "message": "Forbidden: You do not have sufficient permissions to rename this branch."
        }
    elif response.status_code == 404:
        return {
            "status": "error",
            "message": "Branch not found."
        }
    elif response.status_code == 422:
        return {
            "status": "error",
            "message": "Validation failed or the endpoint has been spammed."
        }
    else:
        response.raise_for_status()


def merge_repository_branch(user_id, owner, repo, base, head, commit_message=None):
    """
    Merge a branch into another in a GitHub repository.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - owner: The account owner of the repository.
    - repo: The name of the repository.
    - base: The base branch that the head branch will be merged into.
    - head: The branch or commit SHA1 to merge.
    - commit_message (optional): The commit message to use for the merge commit.
      If omitted, a default message will be used.

    Returns:
    - A dictionary with the status and result of the merge.
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json",
    }

    url = f"https://api.github.com/repos/{owner}/{repo}/merges"

    data = {
        "base": base,
        "head": head,
        "commit_message": commit_message or "Merge branch '" + head + "' into '" + base + "'"
    }

    response = requests.post(url, headers=headers, json=data)

    if response.status_code == 201:
        return {
            "status": "success",
            "message": f"Successfully merged '{head}' into '{base}'",
            "merge_commit": response.json()
        }
    elif response.status_code == 204:
        return {
            "status": "info",
            "message": f"'{head}' is already merged into '{base}'."
        }
    elif response.status_code == 403:
        return {
            "status": "error",
            "message": "Forbidden: You do not have the required permissions to perform this merge."
        }
    elif response.status_code == 404:
        return {
            "status": "error",
            "message": f"Not found: The base or head branch '{base}' or '{head}' does not exist."
        }
    elif response.status_code == 409:
        return {
            "status": "error",
            "message": "Conflict: There is a merge conflict that needs to be resolved."
        }
    elif response.status_code == 422:
        return {
            "status": "error",
            "message": "Validation failed or the endpoint has been spammed."
        }
    else:
        response.raise_for_status()
