import requests
from auth_utils import fetch_third_party_credentials

BASE_URL = "https://gitlab.com/api/v4"


def get_single_project(user_id, project_id, license=False, statistics=False, with_custom_attributes=False):
    """
    Fetches details of a specific GitLab project.

    Args:
        user_id (str): The ID of the user to retrieve credentials.
        project_id (str/int): The ID or URL-encoded path of the project.
        license (bool): Include license data of the project (optional).
        statistics (bool): Include project statistics (optional, available to Reporter role and above).
        with_custom_attributes (bool): Include custom attributes in the response (optional, admin only).

    Returns:
        dict: Project data if successful, or error message if failed.
    """
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    headers = {"Authorization": f"Bearer {access_token}"}

    params = {
        "license": license,
        "statistics": statistics,
        "with_custom_attributes": with_custom_attributes,
    }

    try:
        response = requests.get(
            f"{BASE_URL}/projects/{project_id}",
            headers=headers,
            params=params
        )

        if response.status_code == 200:
            return response.json()
        else:
            return {
                "error": True,
                "status_code": response.status_code,
                "message": response.json().get("message", "Failed to fetch project details.")
            }

    except requests.exceptions.RequestException as e:
        return {"error": True, "message": str(e)}


def list_projects(
    user_id=None,
    archived=None,
    membership=None,
    owned=None,
    order_by="created_at",
    sort="desc",
    search=None,
    visibility=None,
    statistics=False,
    with_issues_enabled=None,
    with_merge_requests_enabled=None,
    simple=True,
    per_page=20,
    page=1
):
    """
    Lists visible projects for the authenticated user or public projects if unauthenticated.

    Args:
        user_id (str): User ID for fetching credentials. Optional if fetching public projects.
        archived (bool): Filter by archived status.
        membership (bool): Limit to projects where the user is a member.
        owned (bool): Limit to projects owned by the current user.
        order_by (str): Field to order results by (id, name, created_at, updated_at, star_count).
        sort (str): Sort order ('asc' or 'desc').
        search (str): Search term to filter projects by name, path, or description.
        visibility (str): Filter by visibility ('public', 'internal', 'private').
        statistics (bool): Include project statistics (requires Reporter role or higher).
        with_issues_enabled (bool): Filter by projects with issues feature enabled.
        with_merge_requests_enabled (bool): Filter by projects with merge requests feature enabled.
        simple (bool): Return only limited fields (recommended for public projects).
        per_page (int): Number of results per page (max 100).
        page (int): Page number to retrieve.

    Returns:
        dict: A list of projects or an error message if the request fails.
    """
    headers = {}
    if user_id:
        credentials = fetch_third_party_credentials(user_id, "gitlab")
        access_token = credentials.get("access_token")
        if access_token:
            headers["Authorization"] = f"Bearer {access_token}"

    params = {
        "archived": archived,
        "membership": membership,
        "owned": owned,
        "order_by": order_by,
        "sort": sort,
        "search": search,
        "visibility": visibility,
        "statistics": statistics,
        "with_issues_enabled": with_issues_enabled,
        "with_merge_requests_enabled": with_merge_requests_enabled,
        "simple": simple,
        "per_page": per_page,
        "page": page,
    }

    params = {key: value for key, value in params.items() if value is not None}

    try:
        response = requests.get(
            f"{BASE_URL}/projects", headers=headers, params=params)

        if response.status_code == 200:
            return response.json()
        else:
            return {
                "error": True,
                "status_code": response.status_code,
                "message": response.json().get("message", "Failed to list projects.")
            }

    except requests.exceptions.RequestException as e:
        return {"error": True, "message": str(e)}


def list_user_owner_projects(
    user_id,
    owner_user_id,
    archived=None,
    order_by="created_at",
    sort="desc",
    search=None,
    visibility=None,
    statistics=False,
    with_issues_enabled=None,
    with_merge_requests_enabled=None,
    simple=True,
    per_page=20,
    page=1
):
    """
    Lists visible projects owned by the specified user. Returns only public projects if unauthenticated.

    Args:
        user_id (str): The user ID to fetch credentials.
        owner_user_id (str): The ID or username of the user whose projects are to be listed.
        archived (bool): Filter by archived status.
        order_by (str): Field to order results by (id, name, created_at, updated_at, star_count).
        sort (str): Sort order ('asc' or 'desc'). Default is 'desc'.
        search (str): Search term to filter projects by name, path, or description.
        visibility (str): Filter by project visibility ('public', 'internal', 'private').
        statistics (bool): Include project statistics (requires Reporter role or higher).
        with_issues_enabled (bool): Filter by projects with issues feature enabled.
        with_merge_requests_enabled (bool): Filter by projects with merge requests feature enabled.
        simple (bool): Return only limited fields (recommended for public projects).
        per_page (int): Number of results per page (max 100).
        page (int): Page number to retrieve.

    Returns:
        dict: A list of projects or an error message if the request fails.
    """
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    headers = {"Authorization": f"Bearer {access_token}"}

    params = {
        "archived": archived,
        "order_by": order_by,
        "sort": sort,
        "search": search,
        "visibility": visibility,
        "statistics": statistics,
        "with_issues_enabled": with_issues_enabled,
        "with_merge_requests_enabled": with_merge_requests_enabled,
        "simple": simple,
        "per_page": per_page,
        "page": page,
    }

    params = {key: value for key, value in params.items() if value is not None}

    try:
        response = requests.get(
            f"{BASE_URL}/users/{owner_user_id}/projects", headers=headers, params=params)

        if response.status_code == 200:
            return {
                "status": "success",
                "projects": response.json()
            }
        else:
            return {
                "error": True,
                "status_code": response.status_code,
                "message": response.json().get("message", "Failed to list user projects.")
            }

    except requests.exceptions.RequestException as e:
        return {"error": True, "message": str(e)}


def create_project(
    user_id,
    name=None,
    path=None,
    namespace_id=None,
    visibility="private",
    description=None,
    initialize_with_readme=False,
    issues_enabled=True,
    merge_requests_enabled=True,
    wiki_enabled=False,
    auto_devops_enabled=False,
    request_access_enabled=True,
    only_allow_merge_if_pipeline_succeeds=True,
    tags=None
):
    """
    Creates a new project owned by the authenticated user.

    Args:
        user_id (str): The ID of the authenticated user to fetch credentials.
        name (str): Name of the new project (required if path isn't provided).
        path (str): Repository path for the new project (required if name isn't provided).
        namespace_id (int): Namespace ID for the new project (optional).
        visibility (str): Project visibility level ('public', 'internal', or 'private').
        description (str): Short project description.
        initialize_with_readme (bool): Initialize the project with a README file.
        issues_enabled (bool): Enable issues feature for the project.
        merge_requests_enabled (bool): Enable merge requests feature for the project.
        wiki_enabled (bool): Enable wiki feature for the project.
        auto_devops_enabled (bool): Enable Auto DevOps for the project.
        request_access_enabled (bool): Allow users to request member access.
        only_allow_merge_if_pipeline_succeeds (bool): Only allow merge if pipeline succeeds.
        tags (list): List of tags to assign to the project.

    Returns:
        dict: The created project details or an error message if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    payload = {
        "name": name,
        "path": path,
        "namespace_id": namespace_id,
        "visibility": visibility,
        "description": description,
        "initialize_with_readme": initialize_with_readme,
        "issues_enabled": issues_enabled,
        "merge_requests_enabled": merge_requests_enabled,
        "wiki_enabled": wiki_enabled,
        "auto_devops_enabled": auto_devops_enabled,
        "request_access_enabled": request_access_enabled,
        "only_allow_merge_if_pipeline_succeeds": only_allow_merge_if_pipeline_succeeds,
        "tag_list": ",".join(tags) if tags else None
    }

    payload = {key: value for key,
               value in payload.items() if value is not None}

    try:
        response = requests.post(
            f"{BASE_URL}/projects", headers=headers, json=payload)

        if response.status_code == 201:
            return response.json()
        else:
            return {
                "error": True,
                "status_code": response.status_code,
                "message": response.json().get("message", "Failed to create the project.")
            }

    except requests.exceptions.RequestException as e:
        return {"error": True, "message": str(e)}


def update_project(
    user_id,
    project_id,
    name=None,
    description=None,
    default_branch=None,
    visibility=None,
    allow_merge_on_skipped_pipeline=None,
    auto_devops_enabled=None,
    only_allow_merge_if_pipeline_succeeds=None,
    only_allow_merge_if_all_discussions_are_resolved=None,
    remove_source_branch_after_merge=None,
    request_access_enabled=None,
    shared_runners_enabled=None,
    topics=None,
    tag_list=None,
    wiki_enabled=None,
    issues_enabled=None,
    merge_requests_enabled=None
):
    """
    Updates an existing project on GitLab.

    Args:
        user_id (str): The ID of the authenticated user to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project.
        name (str): New name of the project.
        description (str): New description of the project.
        default_branch (str): New default branch of the project.
        visibility (str): Project visibility level ('public', 'internal', or 'private').
        allow_merge_on_skipped_pipeline (bool): Allow merging on skipped pipeline jobs.
        auto_devops_enabled (bool): Enable or disable Auto DevOps.
        only_allow_merge_if_pipeline_succeeds (bool): Only allow merge if pipeline succeeds.
        only_allow_merge_if_all_discussions_are_resolved (bool): Only allow merge if all discussions are resolved.
        remove_source_branch_after_merge (bool): Automatically remove source branch after merge.
        request_access_enabled (bool): Allow users to request member access.
        shared_runners_enabled (bool): Enable or disable shared runners.
        topics (list): List of topics for the project.
        tag_list (list): List of tags for the project (Deprecated, use topics).
        wiki_enabled (bool): Enable or disable the wiki feature.
        issues_enabled (bool): Enable or disable the issues feature.
        merge_requests_enabled (bool): Enable or disable the merge requests feature.

    Returns:
        dict: The updated project details or an error message if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    payload = {
        "name": name,
        "description": description,
        "default_branch": default_branch,
        "visibility": visibility,
        "allow_merge_on_skipped_pipeline": allow_merge_on_skipped_pipeline,
        "auto_devops_enabled": auto_devops_enabled,
        "only_allow_merge_if_pipeline_succeeds": only_allow_merge_if_pipeline_succeeds,
        "only_allow_merge_if_all_discussions_are_resolved": only_allow_merge_if_all_discussions_are_resolved,
        "remove_source_branch_after_merge": remove_source_branch_after_merge,
        "request_access_enabled": request_access_enabled,
        "shared_runners_enabled": shared_runners_enabled,
        "topics": topics if topics else None,
        "tag_list": ",".join(tag_list) if tag_list else None,
        "wiki_enabled": wiki_enabled,
        "issues_enabled": issues_enabled,
        "merge_requests_enabled": merge_requests_enabled
    }

    payload = {key: value for key,
               value in payload.items() if value is not None}

    try:
        response = requests.put(
            f"{BASE_URL}/projects/{project_id}", headers=headers, json=payload
        )

        if response.status_code == 200:
            return response.json()
        else:
            return {
                "error": True,
                "status_code": response.status_code,
                "message": response.json().get("message", "Failed to update the project.")
            }

    except requests.exceptions.RequestException as e:
        return {"error": True, "message": str(e)}


def archive_project(user_id, project_id):
    """
    Archives a project on GitLab.

    Args:
        user_id (str): The ID of the authenticated user to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project to be archived.

    Returns:
        dict: A dictionary containing the response details. Includes error information if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    try:
        response = requests.post(
            f"{BASE_URL}/projects/{project_id}/archive",
            headers=headers
        )

        if response.status_code == 201:
            return {
                "success": True,
                "message": f"Project '{project_id}' archived successfully.",
                "data": response.json()
            }
        elif response.status_code == 404:
            return {
                "error": True,
                "status_code": 404,
                "message": "Project not found or user does not have sufficient permissions."
            }
        else:
            return {
                "error": True,
                "status_code": response.status_code,
                "message": response.json().get("message", "Failed to archive the project.")
            }

    except requests.exceptions.RequestException as e:
        return {"error": True, "message": str(e)}


def unarchive_project(user_id, project_id):
    """
    Unarchives a project on GitLab.

    Args:
        user_id (str): The ID of the authenticated user to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project to be unarchived.

    Returns:
        dict: A dictionary containing the response details. Includes error information if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    try:
        response = requests.post(
            f"{BASE_URL}/projects/{project_id}/unarchive",
            headers=headers
        )

        if response.status_code == 201:
            return {
                "success": True,
                "message": f"Project '{project_id}' unarchived successfully.",
                "data": response.json()
            }
        elif response.status_code == 404:
            return {
                "error": True,
                "status_code": 404,
                "message": "Project not found or user does not have sufficient permissions."
            }
        else:
            return {
                "error": True,
                "status_code": response.status_code,
                "message": response.json().get("message", "Failed to unarchive the project.")
            }

    except requests.exceptions.RequestException as e:
        return {"error": True, "message": str(e)}


def delete_project(user_id, project_id, permanently_remove=False, full_path=None):
    """
    Deletes a project on GitLab.

    Args:
        user_id (str): The ID of the authenticated user to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project to delete.
        permanently_remove (bool): Whether to immediately delete the project if it is marked for deletion (Premium/Ultimate only).
        full_path (str): Full path of the project (required for permanently_remove).

    Returns:
        dict: A dictionary containing the response details. Includes error information if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    params = {}
    if permanently_remove:
        params["permanently_remove"] = "true"
        if full_path:
            params["full_path"] = full_path

    try:
        response = requests.delete(
            f"{BASE_URL}/projects/{project_id}",
            headers=headers,
            params=params
        )

        if response.status_code == 202:
            return {
                "success": True,
                "message": f"Project '{project_id}' is marked for deletion.",
                "data": response.json()
            }
        elif response.status_code == 204:
            return {
                "success": True,
                "message": f"Project '{project_id}' deleted successfully."
            }
        else:
            return {
                "error": True,
                "status_code": response.status_code,
                "message": response.json().get("message", "Failed to delete the project.")
            }

    except requests.exceptions.RequestException as e:
        return {"error": True, "message": str(e)}


def restore_project(user_id, project_id):
    """
    Restores a project marked for deletion on GitLab.

    Args:
        user_id (str): The ID of the authenticated user to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project to restore.

    Returns:
        dict: A dictionary containing the response details. Includes error information if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    try:
        response = requests.post(
            f"{BASE_URL}/projects/{project_id}/restore",
            headers=headers
        )

        if response.status_code == 200:
            return {
                "success": True,
                "message": f"Project '{project_id}' restored successfully.",
                "data": response.json()
            }
        else:
            return {
                "error": True,
                "status_code": response.status_code,
                "message": response.json().get("message", "Failed to restore the project.")
            }

    except requests.exceptions.RequestException as e:
        return {"error": True, "message": str(e)}


def transfer_project(user_id, project_id, namespace):
    """
    Transfers a project to a new namespace on GitLab.

    Args:
        user_id (str): The ID of the authenticated user to fetch credentials.
        project_id (int or str): The ID or URL-encoded path of the project to transfer.
        namespace (int or str): The ID or path of the new namespace.

    Returns:
        dict: A dictionary containing the response details. Includes error information if the request fails.
    """
    headers = {}
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    params = {"namespace": namespace}

    try:
        response = requests.put(
            f"{BASE_URL}/projects/{project_id}/transfer",
            headers=headers,
            params=params
        )

        if response.status_code == 200:
            return {
                "success": True,
                "message": f"Project '{project_id}' transferred to namespace '{namespace}' successfully.",
                "data": response.json()
            }
        else:
            return {
                "error": True,
                "status_code": response.status_code,
                "message": response.json().get("message", "Failed to transfer the project.")
            }

    except requests.exceptions.RequestException as e:
        return {"error": True, "message": str(e)}
