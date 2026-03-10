import requests
from auth_utils import fetch_third_party_credentials

BASE_URL = "https://gitlab.com/api/v4"


def list_issues_in_repository(user_id, project_id, state="opened", assignee=None, labels=None, per_page=30, page=1):
    """
    List issues in a specific GitLab repository.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - project_id: The ID or URL-encoded path of the project.
    - state: State of the issues. Can be 'opened', 'closed', or 'all'. Default is 'opened'.
    - assignee: Specifies the assignee of the issue. Default is None.
    - labels: Comma-separated list of label names. Default is None.
    - per_page: Number of results per page (max 100). Default is 30.
    - page: Page number of the results to fetch. Default is 1.

    Returns:
    - A dictionary with the status and a list of issues (issue title and URL).
    """
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    url = f"{BASE_URL}/projects/{project_id}/issues"
    params = {
        "state": state,
        "assignee": assignee,
        "labels": labels,
        "per_page": per_page,
        "page": page
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        issues = response.json()
        return {
            "status": "success",
            "issues": [{"title": issue["title"], "url": issue["web_url"]} for issue in issues],
        }
    else:
        response.raise_for_status()


def list_group_issues(user_id, group_id, state="opened", assignee=None, labels=None, per_page=30, page=1):
    """
    List issues in a specific GitLab group.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - group_id: The ID or URL-encoded path of the group.
    - state: State of the issues. Can be 'opened', 'closed', or 'all'. Default is 'opened'.
    - assignee: Specifies the assignee of the issue. Default is None.
    - labels: Comma-separated list of label names. Default is None.
    - per_page: Number of results per page (max 100). Default is 30.
    - page: Page number of the results to fetch. Default is 1.

    Returns:
    - A dictionary with the status and a list of issues (issue title and URL).
    """
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    url = f"{BASE_URL}/groups/{group_id}/issues"
    params = {
        "state": state,
        "assignee": assignee,
        "labels": labels,
        "per_page": per_page,
        "page": page
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        issues = response.json()
        return {
            "status": "success",
            "issues": [{"title": issue["title"], "url": issue["web_url"]} for issue in issues],
        }
    else:
        response.raise_for_status()


def list_project_issues(user_id, project_id, state="opened", assignee=None, labels=None, per_page=30, page=1):
    """
    List issues for a specific GitLab project.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - project_id: The ID or URL-encoded path of the project.
    - state: State of the issues. Can be 'opened', 'closed', or 'all'. Default is 'opened'.
    - assignee: The assignee of the issue. Default is None.
    - labels: Comma-separated list of label names. Default is None.
    - per_page: Number of results per page (max 100). Default is 30.
    - page: Page number of the results to fetch. Default is 1.

    Returns:
    - A dictionary with the status and a list of issues (issue title and URL).
    """
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    url = f"{BASE_URL}/projects/{project_id}/issues"
    params = {
        "state": state,
        "assignee": assignee,
        "labels": labels,
        "per_page": per_page,
        "page": page
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        issues = response.json()
        return {
            "status": "success",
            "issues": [{"title": issue["title"], "url": issue["web_url"]} for issue in issues],
        }
    else:
        response.raise_for_status()


def get_single_issue(user_id, issue_id):
    """
    Get a single GitLab issue by its ID.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - issue_id: The ID of the issue to retrieve.

    Returns:
    - A dictionary with the status and the issue details (title, description, URL).
    """
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    url = f"{BASE_URL}/issues/{issue_id}"

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        issue = response.json()
        return {
            "status": "success",
            "issue": {
                "title": issue["title"],
                "description": issue["description"],
                "url": issue["web_url"],
                "assignee": issue.get("assignee", {}).get("username"),
                "labels": issue.get("labels"),
                "state": issue["state"]
            },
        }
    else:
        response.raise_for_status()


def get_single_project_issue(user_id, project_id, issue_iid):
    """
    Get a single issue from a project by its IID.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - project_id: The ID of the GitLab project.
    - issue_iid: The internal ID of the issue in the project.

    Returns:
    - A dictionary with the status and issue details (title, description, etc.).
    """
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    url = f"{BASE_URL}/projects/{project_id}/issues/{issue_iid}"

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        issue = response.json()
        return {
            "status": "success",
            "issue": {
                "title": issue["title"],
                "description": issue["description"],
                "url": issue["web_url"],
                "assignee": issue.get("assignee", {}).get("username"),
                "labels": issue.get("labels"),
                "state": issue["state"]
            },
        }
    else:
        response.raise_for_status()


def create_new_project_issue(user_id, project_id, title, description=None, assignee_id=None, labels=None, due_date=None, confidential=False):
    """
    Create a new issue in a GitLab project.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - project_id: The ID of the GitLab project.
    - title: The title of the new issue.
    - description: The description of the issue (optional).
    - assignee_id: The ID of the user to assign the issue to (optional).
    - labels: A comma-separated list of label names to assign to the new issue (optional).
    - due_date: The due date for the issue (optional, format: YYYY-MM-DD).
    - confidential: Whether the issue should be confidential (default is False).

    Returns:
    - A dictionary with the status and issue details (ID, title, description, etc.).
    """
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    url = f"{BASE_URL}/projects/{project_id}/issues"

    data = {
        "title": title,
        "description": description,
        "assignee_id": assignee_id,
        "labels": labels,
        "due_date": due_date,
        "confidential": confidential,
    }

    data = {key: value for key, value in data.items() if value is not None}

    response = requests.post(url, headers=headers, data=data)

    if response.status_code == 201:
        issue = response.json()
        return {
            "status": "success",
            "issue": {
                "id": issue["id"],
                "title": issue["title"],
                "description": issue["description"],
                "url": issue["web_url"],
                "assignee": issue.get("assignee", {}).get("username"),
                "labels": issue.get("labels"),
                "state": issue["state"],
            },
        }
    else:
        response.raise_for_status()


def edit_project_issue(user_id, project_id, issue_iid, title=None, description=None, assignee_ids=None, labels=None, due_date=None, state_event=None, confidential=False, weight=None):
    """
    Edit an existing issue in a GitLab project.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - project_id: The ID of the GitLab project.
    - issue_iid: The internal ID of the issue.
    - title: The title of the issue (optional).
    - description: The description of the issue (optional).
    - assignee_ids: The IDs of the users to assign the issue to (optional).
    - labels: A comma-separated list of labels to assign to the issue (optional).
    - due_date: The due date for the issue (optional, format: YYYY-MM-DD).
    - state_event: The state event to apply to the issue ('close' or 'reopen') (optional).
    - confidential: Whether the issue should be confidential (default is False).
    - weight: The weight of the issue (optional, only available on Premium/Ultimate).

    Returns:
    - A dictionary with the status and updated issue details.
    """
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    url = f"{BASE_URL}/projects/{project_id}/issues/{issue_iid}"

    data = {
        "title": title,
        "description": description,
        "assignee_ids": assignee_ids,
        "labels": labels,
        "due_date": due_date,
        "state_event": state_event,
        "confidential": confidential,
        "weight": weight,
    }

    data = {key: value for key, value in data.items() if value is not None}

    response = requests.put(url, headers=headers, data=data)

    if response.status_code == 200:
        issue = response.json()
        return {
            "status": "success",
            "issue": {
                "id": issue["id"],
                "title": issue["title"],
                "description": issue["description"],
                "state": issue["state"],
                "labels": issue.get("labels"),
                "assignees": issue.get("assignees"),
                "due_date": issue["due_date"],
                "confidential": issue["confidential"],
                "weight": issue.get("weight"),
                "web_url": issue["web_url"]
            },
        }
    else:
        response.raise_for_status()


def delete_project_issue(user_id, project_id, issue_iid):
    """
    Delete an existing issue in a GitLab project.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - project_id: The ID of the GitLab project.
    - issue_iid: The internal ID of the issue.

    Returns:
    - A dictionary indicating the result of the delete action.
    """
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    url = f"{BASE_URL}/projects/{project_id}/issues/{issue_iid}"

    response = requests.delete(url, headers=headers)

    if response.status_code == 204:
        return {"status": "success", "message": "Issue deleted successfully."}
    else:
        response.raise_for_status()
