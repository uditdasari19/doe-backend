from typing import Optional
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig
from tools.notion.utils.pages import create_new_page


class CreateNewPageRequest(BaseModel):
    user_id: str = Field(
        description="The user ID for whom the new Notion page will be created.",
        example="user123",
    )
    title: str = Field(
        description="The title of the new Notion page.",
        example="My New Page",
    )


class CreateNewPageResponse(BaseModel):
    page_id: Optional[str] = Field(
        description="The ID of the newly created Notion page.",
        example="b55c9c91-384d-452b-81db-d1ef79372b75",
    )
    error: Optional[str] = Field(
        description="An error message if the operation failed.",
        example="Failed to create new page. Please reauthorize your Notion account.",
    )


@tool
def create_new_notion_page(
    request: CreateNewPageRequest, config: RunnableConfig = None
) -> CreateNewPageResponse:
    """
    Create a new page in the user's Notion workspace.
    """
    result = create_new_page(request.user_id, request.title)
    if result:
        return CreateNewPageResponse(page_id=result["id"])
    else:
        return CreateNewPageResponse(error="Failed to create new page.")
