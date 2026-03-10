from tools.gitlab.tools.branches.get_repository_branch_tool import get_repository_branch_tool
from tools.gitlab.tools.branches.list_repository_branches_tool import list_repository_branches_tool
from tools.gitlab.tools.commits.get_commit_comments_tool import get_commit_comments_tool
from tools.gitlab.tools.commits.get_commit_diff_tool import get_commit_diff_tool
from tools.gitlab.tools.commits.list_repository_commits_tool import list_repository_commits_tool
from tools.gitlab.tools.issues.get_single_issue_tool import get_single_issue_tool
from tools.gitlab.tools.issues.list_group_issues_tool import list_group_issues_tool
from tools.gitlab.tools.issues.list_issues_in_repository_tool import list_issues_in_repository_tool
from tools.gitlab.tools.projects.list_projects_tool import list_projects_tool
from tools.gitlab.tools.projects.get_single_project_tool import get_single_project_tool
from tools.gitlab.tools.projects.list_user_owner_projects_tool import list_user_owner_projects_tool
from tools.gitlab.tools.users.get_authenticated_user_tool import get_authenticated_user_tool

TOOLS = [
    get_repository_branch_tool,
    list_repository_branches_tool,
    get_commit_comments_tool,
    get_commit_diff_tool,
    list_repository_commits_tool,
    get_single_issue_tool,
    list_group_issues_tool,
    list_issues_in_repository_tool,
    list_projects_tool,
    get_single_project_tool,
    list_user_owner_projects_tool,
    get_authenticated_user_tool
]
