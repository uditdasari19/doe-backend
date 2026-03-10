import requests
from auth_utils import fetch_third_party_credentials

USER_REPOS_URL = "https://api.github.com/user/repos"
ORG_REPOS_URL = "https://api.github.com/orgs/{organization}/repos"
OWNER_REPOS_URL = "https://api.github.com/repos/{owner}/{repo}"
USER_REPOS_URL = "https://api.github.com/users/{username}/repos"


def list_organization_repositories(user_id, organization, repo_type="all"):
    """
    List GitHub repositories for a given organization.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - organization: The name of the GitHub organization.
    - repo_type (optional): Specifies the type of repositories to return.
        Can be 'all', 'public', 'private', 'forks', 'sources', or 'member'.
        Default is 'all'.

    Returns:
    - A dictionary with the status and a list of repositories (name and URL).
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    url = ORG_REPOS_URL.format(organization=organization)
    params = {"type": repo_type}

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        repos = response.json()
        return {
            "status": "success",
            "repos": [{"name": repo["name"], "url": repo["html_url"]} for repo in repos],
        }
    else:
        response.raise_for_status()


def create_organization_repository(user_id, organization, repo_name, description="", homepage="https://github.com", private=False):
    """
    Create a new GitHub repository in a given organization.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - organization: The name of the GitHub organization.
    - repo_name: The name of the repository to create.
    - description (optional): The description of the repository.
    - homepage: A URL with more information about the repository.
    - private (optional): Boolean indicating if the repo should be private. Default is False (public).

    Returns:
    - A dictionary with the status and details of the created repository.
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    payload = {
        "name": repo_name,
        "description": description,
        "homepage": homepage,
        "private": private,
        "has_issues": True,
        "has_projects": True,
        "has_wiki": True,
    }

    url = ORG_REPOS_URL.format(organization=organization)

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code == 201:
        repo = response.json()
        return {
            "status": "success",
            "message": "Repository created successfully",
            "repo": {
                "name": repo["name"],
                "url": repo["html_url"],
                "description": repo.get("description", "No description"),
                "private": repo["private"],
                "created_at": repo["created_at"],
            },
        }
    else:
        return {
            "status": "error",
            "message": response.json().get("message", "Failed to create repository"),
            "status_code": response.status_code,
        }


def get_repository(user_id, owner, repo_name):
    """
    Fetch details of a specific repository.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - owner: The account owner of the repository. The name is not case sensitive.
    - repo_name: The name of the repository to retrieve.

    Returns:
    - A dictionary with the status and details of the repository.
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    url = OWNER_REPOS_URL.format(
        owner=owner, repo=repo_name)

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        repo = response.json()
        return {
            "status": "success",
            "repo": {
                "name": repo["name"],
                "full_name": repo["full_name"],
                "description": repo.get("description", "No description"),
                "html_url": repo["html_url"],
                "visibility": repo.get("visibility", "public"),
                "private": repo["private"],
                "forks_count": repo["forks_count"],
                "stargazers_count": repo["stargazers_count"],
                "open_issues_count": repo["open_issues_count"],
                "default_branch": repo["default_branch"],
                "created_at": repo["created_at"],
                "updated_at": repo["updated_at"],
                "language": repo.get("language"),
                "topics": repo.get("topics", []),
            }
        }
    elif response.status_code == 404:
        return {
            "status": "error",
            "message": f"Repository '{repo_name}' not found in organization '{organization}'.",
            "status_code": response.status_code,
        }
    else:
        return {
            "status": "error",
            "message": response.json().get("message", "Failed to retrieve repository"),
            "status_code": response.status_code,
        }


def update_github_repo(owner, repo_name, description=None, homepage=None, private=False,
                       visibility=None, has_issues=True, has_projects=True, has_wiki=True,
                       is_template=False, default_branch=None, allow_squash_merge=True,
                       allow_merge_commit=True, allow_rebase_merge=True, allow_auto_merge=False,
                       delete_branch_on_merge=False, allow_update_branch=False,
                       squash_merge_commit_title=None, squash_merge_commit_message=None,
                       merge_commit_title=None, merge_commit_message=None, archived=False,
                       allow_forking=False, web_commit_signoff_required=False):
    """
    Update a GitHub repository with new settings.

    Parameters:
    - owner: The account owner of the repository (e.g., 'username').
    - repo_name: The name of the repository (e.g., 'my-repository').
    - description: New description for the repository.
    - homepage: New URL for the repository homepage.
    - private: Whether to make the repository private.
    - visibility: 'public' or 'private' for the repository visibility.
    - has_issues: Enable or disable issues.
    - has_projects: Enable or disable projects.
    - has_wiki: Enable or disable wiki.
    - is_template: Set whether the repository is a template.
    - default_branch: The default branch for the repository.
    - allow_squash_merge: Whether to allow squash merges for pull requests.
    - allow_merge_commit: Whether to allow merge commits for pull requests.
    - allow_rebase_merge: Whether to allow rebase merges for pull requests.
    - allow_auto_merge: Whether to allow auto-merge for pull requests.
    - delete_branch_on_merge: Whether to delete the branch after merging.
    - allow_update_branch: Whether to allow update of outdated pull request branches.
    - squash_merge_commit_title: Title to use for squash merge commits.
    - squash_merge_commit_message: Message to use for squash merge commits.
    - merge_commit_title: Title to use for merge commit messages.
    - merge_commit_message: Message to use for merge commit messages.
    - archived: Whether the repository should be archived.
    - allow_forking: Whether forking is allowed for the repository.
    - web_commit_signoff_required: Whether sign-off is required for web-based commits.

    Returns:
    - A dictionary with the status and details of the response.
    """
    credentials = fetch_third_party_credentials(owner, "github")
    access_token = credentials.get("access_token")

    url = OWNER_REPOS_URL.format(owner=owner, repo=repo_name)

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    data = {
        "description": description,
        "homepage": homepage,
        "private": private,
        "visibility": visibility,
        "has_issues": has_issues,
        "has_projects": has_projects,
        "has_wiki": has_wiki,
        "is_template": is_template,
        "default_branch": default_branch,
        "allow_squash_merge": allow_squash_merge,
        "allow_merge_commit": allow_merge_commit,
        "allow_rebase_merge": allow_rebase_merge,
        "allow_auto_merge": allow_auto_merge,
        "delete_branch_on_merge": delete_branch_on_merge,
        "allow_update_branch": allow_update_branch,
        "squash_merge_commit_title": squash_merge_commit_title,
        "squash_merge_commit_message": squash_merge_commit_message,
        "merge_commit_title": merge_commit_title,
        "merge_commit_message": merge_commit_message,
        "archived": archived,
        "allow_forking": allow_forking,
        "web_commit_signoff_required": web_commit_signoff_required
    }

    data = {key: value for key, value in data.items() if value is not None}

    response = requests.patch(url, headers=headers, json=data)

    if response.status_code == 200:
        return {
            "status": "success",
            "message": "Repository updated successfully",
            "data": response.json(),
        }
    else:
        return {
            "status": "error",
            "message": response.json().get("message", "Failed to update repository"),
            "status_code": response.status_code,
        }


def delete_github_repo(owner, repo_name):
    """
    Deletes a GitHub repository.

    Parameters:
    - owner: The owner of the GitHub account (e.g., 'username').
    - repo_name: The name of the repository (e.g., 'my-repo').

    Returns:
    - A dictionary with the status and details of the response.
    """
    credentials = fetch_third_party_credentials(owner, "github")
    access_token = credentials.get("access_token")

    url = OWNER_REPOS_URL.format(owner=owner, repo=repo_name)

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    response = requests.delete(url, headers=headers)

    if response.status_code == 204:
        return {
            "status": "success",
            "message": "Repository deleted successfully",
        }
    elif response.status_code == 403:
        return {
            "status": "error",
            "message": "You do not have permission to delete this repository (forbidden)."
        }
    elif response.status_code == 404:
        return {
            "status": "error",
            "message": "Repository not found or does not exist."
        }
    else:
        return {
            "status": "error",
            "message": response.json().get("message", "Unknown error while deleting the repository"),
            "status_code": response.status_code,
        }


def list_public_repositories(user_id, since=None):
    """
    Lists public repositories in the order they were created.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - since: Optional. The ID of the last repository to start listing from.

    Returns:
    - A list of public repositories or an error message.
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }
    params = {}
    if since:
        params['since'] = since

    response = requests.get(
        "https://api.github.com/repositories", headers=headers, params=params)

    if response.status_code == 200:
        return response.json()
    elif response.status_code == 304:
        return {"status": "No new repositories."}
    else:
        return {
            "status": "error",
            "message": response.json().get("message", "Unknown error"),
            "status_code": response.status_code
        }


def create_own_repository(user_id, repo_name, description=None, homepage=None, private=False,
                          has_issues=True, has_projects=True, has_wiki=True, auto_init=False,
                          gitignore_template=None, license_template=None, allow_squash_merge=True,
                          allow_merge_commit=True, allow_rebase_merge=True, allow_auto_merge=False,
                          delete_branch_on_merge=False, is_template=False):
    """
    Create a new repository for the authenticated GitHub user.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - repo_name: The name of the repository to create.
    - description: A short description of the repository.
    - homepage: A URL with more information about the repository.
    - private: Whether the repository is private. Default is False (public).
    - has_issues: Whether issues are enabled. Default is True.
    - has_projects: Whether projects are enabled. Default is True.
    - has_wiki: Whether the wiki is enabled. Default is True.
    - auto_init: Whether to initialize the repository with a minimal README. Default is False.
    - gitignore_template: The desired language/platform to apply to .gitignore (e.g., "Python").
    - license_template: The license keyword for the open-source license (e.g., "mit").
    - allow_squash_merge: Whether to allow squash merging for pull requests. Default is True.
    - allow_merge_commit: Whether to allow merge commits for pull requests. Default is True.
    - allow_rebase_merge: Whether to allow rebase merges for pull requests. Default is True.
    - allow_auto_merge: Whether to allow auto-merge. Default is False.
    - delete_branch_on_merge: Whether to delete head branches after merging pull requests. Default is False.
    - is_template: Whether the repository is a template. Default is False.

    Returns:
    - A dictionary with the status and details of the response.
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    data = {
        "name": repo_name,
        "description": description,
        "homepage": homepage,
        "private": private,
        "has_issues": has_issues,
        "has_projects": has_projects,
        "has_wiki": has_wiki,
        "auto_init": auto_init,
        "gitignore_template": gitignore_template,
        "license_template": license_template,
        "allow_squash_merge": allow_squash_merge,
        "allow_merge_commit": allow_merge_commit,
        "allow_rebase_merge": allow_rebase_merge,
        "allow_auto_merge": allow_auto_merge,
        "delete_branch_on_merge": delete_branch_on_merge,
        "is_template": is_template
    }

    data = {key: value for key, value in data.items() if value is not None}

    response = requests.post(USER_REPOS_URL, headers=headers, json=data)

    if response.status_code == 201:
        return {
            "status": "success",
            "message": "Repository created successfully",
            "data": response.json(),
        }
    else:
        return {
            "status": "error",
            "message": response.json().get("message", "Failed to create repository"),
            "status_code": response.status_code,
        }


def list_user_repositories(user_id, username, params=None):
    """
    List public repositories for a given GitHub user.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - username: The GitHub username whose repositories are to be listed.
    - params: Optional dictionary with query parameters for filtering the results.
      Example: {"type": "owner", "sort": "created", "direction": "desc", "per_page": 30, "page": 1}

    Returns:
    - A dictionary with the status and details of the response.
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    url = USER_REPOS_URL.format(username=username)

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        return {
            "status": "success",
            "message": "Repositories retrieved successfully",
            "data": response.json(),
        }
    else:
        return {
            "status": "error",
            "message": response.json().get("message", "Failed to retrieve repositories"),
            "status_code": response.status_code,
        }
