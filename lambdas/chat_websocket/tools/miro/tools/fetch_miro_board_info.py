from typing import Optional
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig
from ..utils.boards import fetch_board_info


class FetchMiroBoardInfoRequest(BaseModel):
    user_id: str = Field(
        description="The user ID for whom to fetch the Miro board information.",
        example="user123",
    )
    board_id: str = Field(
        description="The ID of the Miro board to fetch information for.",
        example="uXjVOQOz=",
    )


class FetchMiroBoardInfoResponse(BaseModel):
    board_info: Optional[dict] = Field(
        description="The information of the fetched Miro board.",
    )
    error: Optional[str] = Field(
        description="An error message if the operation failed.",
        example="Failed to fetch board info. Please reauthorize your Miro account.",
    )


@tool
def fetch_miro_board_info(
    request: FetchMiroBoardInfoRequest,
    content_focus: str,
    config: RunnableConfig = None,
) -> FetchMiroBoardInfoResponse:
    """
    Fetch information for a specific Miro board.
    content_focus (str): IMPORTANT - Must explicitly list ALL information you want the tool to return.
            The tool will ONLY return the specific information mentioned in this field
    """
    try:
        board_info = fetch_board_info(request.user_id, request.board_id)
        wrapped_board_info = {"board_info": board_info}
        return FetchMiroBoardInfoResponse(board_info=wrapped_board_info)
    except Exception as e:
        return FetchMiroBoardInfoResponse(error=f"Failed to fetch board info: {str(e)}")
