from typing import Optional
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig
from tools.notion.utils.pages import fetch_page_info


class FetchPageContentRequest(BaseModel):
    user_id: str = Field(
        description="The user ID for whom to fetch the Notion page content.",
        example="user123",
    )
    page_id: str = Field(
        description="The ID of the Notion page to fetch.",
        example="b55c9c91-384d-452b-81db-d1ef79372b75",
    )


class FetchPageContentResponse(BaseModel):
    page_content: Optional[dict] = Field(
        description="The content of the fetched Notion page.",
    )
    error: Optional[str] = Field(
        description="An error message if the operation failed.",
        example="Failed to fetch page content. Please reauthorize your Notion account.",
    )


@tool
def fetch_notion_page_content(
    request: FetchPageContentRequest, content_focus: str, config: RunnableConfig = None
):
    """
    Fetch the content of a specific Notion page.
    content_focus (str): IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field
    """
    result = fetch_page_info(request.user_id, request.page_id)
    # print(result)
    if result:
        return result
    else:
        return FetchPageContentResponse(error="Failed to fetch page content.")
