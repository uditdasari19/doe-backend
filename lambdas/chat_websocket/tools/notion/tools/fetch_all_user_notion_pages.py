from typing import Optional, List
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig
from tools.notion.utils.pages import fetch_all_pages


class FetchAllUserPagesRequest(BaseModel):
    user_id: str = Field(
        description="The user ID for whom to fetch all Notion pages.",
        example="user123",
    )


class NotionPage(BaseModel):
    id: str = Field(description="The ID of the Notion page.", example="page_id_123")
    title: str = Field(description="The title of the Notion page.", example="My Page")


class FetchAllUserPagesResponse(BaseModel):
    pages: Optional[List[NotionPage]] = Field(
        description="A list of Notion pages belonging to the user.",
    )
    error: Optional[str] = Field(
        description="An error message if the operation failed.",
        example="Failed to fetch pages. Please reauthorize your Notion account.",
    )


@tool
def fetch_all_user_notion_pages(
    request: FetchAllUserPagesRequest,
    config: RunnableConfig = None,
) -> FetchAllUserPagesResponse:
    """
    Fetch all pages from the user's Notion workspace.
    """
    result = fetch_all_pages(request.user_id)
    if result:
        pages = [
            NotionPage(
                id=page["id"],
                title=(
                    page["properties"]["title"]["title"][0]["plain_text"]
                    if page["properties"].get("title")
                    and page["properties"]["title"].get("title")
                    else "Untitled"
                ),
            )
            for page in result
        ]
        return FetchAllUserPagesResponse(pages=pages)
    else:
        return FetchAllUserPagesResponse(error="Failed to fetch pages.")
