from typing import Optional
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig
from tools.notion.utils.pages import add_text_to_page


class AddContentToPageRequest(BaseModel):
    user_id: str = Field(
        description="The user ID for whom to add content to the Notion page.",
        example="user123",
    )
    page_id: str = Field(
        description="The ID of the Notion page to add content to.",
        example="b55c9c91-384d-452b-81db-d1ef79372b75",
    )
    text_content: str = Field(
        description="The text content to add to the Notion page.",
        example="This is some new content for the page.",
    )


class AddContentToPageResponse(BaseModel):
    success: Optional[bool] = Field(
        description="Indicates whether the content was successfully added to the page.",
    )
    error: Optional[str] = Field(
        description="An error message if the operation failed.",
        example="Failed to add content to the page. Please reauthorize your Notion account.",
    )


@tool
def add_content_to_notion_page(
    request: AddContentToPageRequest, config: RunnableConfig = None
) -> AddContentToPageResponse:
    """
    Add text content to a specific Notion page.
    """
    result = add_text_to_page(request.user_id, request.page_id, request.text_content)
    if result:
        return AddContentToPageResponse(success=True)
    else:
        return AddContentToPageResponse(
            success=False, error="Failed to add content to the page."
        )
