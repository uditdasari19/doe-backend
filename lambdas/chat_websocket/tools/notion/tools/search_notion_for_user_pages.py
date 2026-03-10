from typing import Optional, List, Dict
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig
from tools.notion.utils.pages import search_notion_pages


class SearchNotionRequest(BaseModel):
    user_id: str = Field(
        description="The ID of the user for whom to search Notion pages.",
        example="user123",
    )
    query: str = Field(
        description="The search query to find Notion pages.",
        example="Project ideas",
    )


class SearchNotionResponse(BaseModel):
    pages: Optional[List[Dict[str, str]]] = Field(
        description="List of matching Notion pages.",
    )
    error: Optional[str] = Field(
        description="An error message if the operation failed.",
        example="Failed to search pages. Please reauthorize your Notion account.",
    )


@tool
def search_notion_for_user_pages(
    request: SearchNotionRequest, config: RunnableConfig = None
) -> SearchNotionResponse:
    """
    Searches for Notion pages matching a given query for a specific user.
    """
    results = search_notion_pages(request.user_id, request.query)
    if results is not None:
        return SearchNotionResponse(pages=results)
    else:
        return SearchNotionResponse(error="Failed to search pages.")
