from typing import Dict, Optional, Union
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.gitlab.utils.commits import list_repository_commits


@tool
def list_repository_commits_tool(
    user_id: str,
    project_id: Union[str, int],
    ref_name: Optional[str] = None,
    since: Optional[str] = None,
    until: Optional[str] = None,
    path: Optional[str] = None,
    author: Optional[str] = None,
    all_commits: bool = False,
    with_stats: bool = False,
    first_parent: bool = False,
    order: str = "default",
    trailers: bool = False,
    config: RunnableConfig = None,
) -> Dict:
    """
    List commits from a GitLab project repository with optional filters.

    Args:
        user_id (str): The authenticated user ID for fetching credentials.
        project_id (Union[str, int]): The ID or URL-encoded path of the project.
        ref_name (Optional[str]): The name of the branch or tag to filter commits by.
        since (Optional[str]): The start date for filtering commits.
        until (Optional[str]): The end date for filtering commits.
        path (Optional[str]): The path to filter commits by.
        author (Optional[str]): The author to filter commits by.
        all_commits (bool): Whether to return all commits.
        with_stats (bool): Whether to return commit statistics.
        first_parent (bool): Whether to return only the first parent commit.
        order (str): The order of the commits.
        trailers (bool): Whether to return commit trailers.

    Returns:
        Dict: A dictionary with commit details or error information.
    """
    try:
        result = list_repository_commits(
            user_id=user_id,
            project_id=project_id,
            ref_name=ref_name,
            since=since,
            until=until,
            path=path,
            author=author,
            all_commits=all_commits,
            with_stats=with_stats,
            first_parent=first_parent,
            order=order,
            trailers=trailers,
        )

        if not result.get("success"):
            return {"status": "error", "message": result.get("message")}

        return {
            "status": "success",
            "message": result.get("message"),
            "commits": result.get("commits", []),
        }

    except Exception as e:
        return {"status": "error", "message": f"Failed to list commits: {str(e)}"}
