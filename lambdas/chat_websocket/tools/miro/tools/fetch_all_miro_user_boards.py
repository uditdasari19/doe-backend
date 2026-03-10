from typing import List, Optional
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig
from ..utils.boards import fetch_all_boards


class FetchAllMiroBoardsRequest(BaseModel):
    user_id: str = Field(
        description="The user ID for whom to fetch all Miro boards.",
        example="user123",
    )


class MiroBoard(BaseModel):
    id: str = Field(
        description="The ID of the Miro board.",
        example="uXjVOQOz=",
    )
    name: str = Field(
        description="The name of the Miro board.",
        example="My Miro Board",
    )


class FetchAllMiroBoardsResponse(BaseModel):
    boards: Optional[List[MiroBoard]] = Field(
        description="A list of all Miro boards for the user.",
    )
    error: Optional[str] = Field(
        description="An error message if the operation failed.",
        example="Failed to fetch boards. Please reauthorize your Miro account.",
    )


@tool
def fetch_all_miro_user_boards(
    request: FetchAllMiroBoardsRequest, config: RunnableConfig = None
) -> FetchAllMiroBoardsResponse:
    """
    Fetch all existing Miro boards for the given user.
    """
    try:
        boards = fetch_all_boards(request.user_id)
        return FetchAllMiroBoardsResponse(
            boards=[MiroBoard(id=board["id"], name=board["name"]) for board in boards]
        )
    except Exception as e:
        return FetchAllMiroBoardsResponse(error=f"Failed to fetch boards: {str(e)}")
