import requests
from auth_utils import fetch_third_party_credentials


def list_issues_assigned_to_user(user_id, filter="assigned", state="open", per_page=30, page=1):
    """
    List issues assigned to the authenticated user across all visible repositories.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - filter: Specifies which kinds of issues to return. Default is 'assigned'.
        Can be 'assigned', 'created', 'mentioned', 'subscribed', 'repos', or 'all'.
    - state: State of the issues. Can be 'open', 'closed', or 'all'. Default is 'open'.
    - per_page: Number of results per page (max 100). Default is 30.
    - page: Page number of the results to fetch. Default is 1.

    Returns:
    - A dictionary with the status and a list of issues (issue title and URL).
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    url = "https://api.github.com/issues"
    params = {
        "filter": filter,
        "state": state,
        "per_page": per_page,
        "page": page
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        issues = response.json()
        return {
            "status": "success",
            "issues": [{"title": issue["title"], "url": issue["html_url"]} for issue in issues],
        }
    else:
        response.raise_for_status()


def list_issues_assigned_in_organization(user_id, organization, filter="assigned", state="open", per_page=30, page=1):
    """
    List issues assigned to the authenticated user within a GitHub organization.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - organization: The name of the GitHub organization.
    - filter: Specifies which kinds of issues to return. Default is 'assigned'.
        Can be 'assigned', 'created', 'mentioned', 'subscribed', 'repos', or 'all'.
    - state: State of the issues. Can be 'open', 'closed', or 'all'. Default is 'open'.
    - per_page: Number of results per page (max 100). Default is 30.
    - page: Page number of the results to fetch. Default is 1.

    Returns:
    - A dictionary with the status and a list of issues (issue title and URL).
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    url = f"https://api.github.com/orgs/{organization}/issues"
    params = {
        "filter": filter,
        "state": state,
        "per_page": per_page,
        "page": page
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        issues = response.json()
        return {
            "status": "success",
            "issues": [{"title": issue["title"], "url": issue["html_url"]} for issue in issues],
        }
    else:
        response.raise_for_status()


def list_issues_in_repository(user_id, owner, repo, state="open", assignee=None, per_page=30, page=1):
    """
    List issues in a specific GitHub repository.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - owner: The owner of the repository.
    - repo: The repository name.
    - state: State of the issues. Can be 'open', 'closed', or 'all'. Default is 'open'.
    - assignee: Specifies the assignee of the issue. Default is None.
    - per_page: Number of results per page (max 100). Default is 30.
    - page: Page number of the results to fetch. Default is 1.

    Returns:
    - A dictionary with the status and a list of issues (issue title and URL).
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    url = f"https://api.github.com/repos/{owner}/{repo}/issues"
    params = {
        "state": state,
        "assignee": assignee,
        "per_page": per_page,
        "page": page
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        issues = response.json()
        return {
            "status": "success",
            "issues": [{"title": issue["title"], "url": issue["html_url"]} for issue in issues],
        }
    else:
        response.raise_for_status()


def create_issue(user_id, owner, repo, title, body=None, assignee=None, milestone=None, labels=None, assignees=None):
    """
    Create a new issue in a specific GitHub repository.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - owner: The owner of the repository.
    - repo: The name of the repository.
    - title: The title of the issue.
    - body: The contents of the issue. Optional.
    - assignee: Login of the user to assign this issue to. Optional.
    - milestone: The milestone number to associate the issue with. Optional.
    - labels: List of labels to associate with the issue. Optional.
    - assignees: List of logins for users to assign to the issue. Optional.

    Returns:
    - A dictionary with the status and the created issue's title and URL.
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    url = f"https://api.github.com/repos/{owner}/{repo}/issues"

    issue_data = {
        "title": title,
        "body": body,
        "assignee": assignee,
        "milestone": milestone,
        "labels": labels,
        "assignees": assignees
    }

    issue_data = {key: value for key,
                  value in issue_data.items() if value is not None}

    response = requests.post(url, headers=headers, json=issue_data)

    if response.status_code == 201:
        issue = response.json()
        return {
            "status": "success",
            "issue": {
                "title": issue["title"],
                "url": issue["html_url"]
            }
        }
    elif response.status_code == 410:
        return {"status": "error", "message": "Issues are disabled in the repository."}
    else:
        response.raise_for_status()


def list_user_issues(user_id, filter="assigned", state="open", labels=None, sort="created", direction="desc", since=None, per_page=30, page=1):
    """
    List issues assigned to the authenticated user across owned and member repositories.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - filter: Type of issues to return. Default is 'assigned'. Can be 'assigned', 'created', 'mentioned', 'subscribed', 'repos', 'all'.
    - state: The state of the issues to return. Default is 'open'. Can be 'open', 'closed', 'all'.
    - labels: Comma-separated list of labels to filter the issues. Optional.
    - sort: Sort the results by. Default is 'created'. Can be 'created', 'updated', 'comments'.
    - direction: Direction of sorting. Default is 'desc'. Can be 'asc' or 'desc'.
    - since: Only show issues last updated after the given time. Optional. Format: 'YYYY-MM-DDTHH:MM:SSZ'.
    - per_page: Number of results per page. Default is 30.
    - page: Page number of the results to fetch. Default is 1.

    Returns:
    - A dictionary with the status and a list of issues with title, URL, and additional information.
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    url = "https://api.github.com/issues"

    params = {
        "filter": filter,
        "state": state,
        "labels": labels,
        "sort": sort,
        "direction": direction,
        "since": since,
        "per_page": per_page,
        "page": page
    }

    params = {key: value for key, value in params.items() if value is not None}

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        issues = response.json()
        return {
            "status": "success",
            "issues": [{
                "title": issue["title"],
                "url": issue["html_url"],
                "state": issue["state"],
                "created_at": issue["created_at"],
                "updated_at": issue["updated_at"]
            } for issue in issues]
        }
    elif response.status_code == 404:
        return {"status": "error", "message": "Resource not found."}
    else:
        response.raise_for_status()
