from typing import Optional
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig
from ..utils.boards import create_new_board


class CreateNewMiroBoardRequest(BaseModel):
    user_id: str = Field(
        description="The user ID for whom the new Miro board will be created.",
        example="user123",
    )
    name: str = Field(
        description="The name of the new Miro board.",
        example="My New Miro Board",
    )
    description: Optional[str] = Field(
        description="An optional description for the new Miro board.",
        example="This is a board for brainstorming ideas.",
        default=None,
    )


class CreateNewMiroBoardResponse(BaseModel):
    board_id: Optional[str] = Field(
        description="The ID of the newly created Miro board.",
        example="uXjVOQOz=",
    )
    error: Optional[str] = Field(
        description="An error message if the operation failed.",
        example="Failed to create new board. Please reauthorize your Miro account.",
    )


@tool
def create_new_miro_board(
    request: CreateNewMiroBoardRequest, config: RunnableConfig = None
) -> CreateNewMiroBoardResponse:
    """
    Create a new board in the user's Miro workspace.
    """
    try:
        result = create_new_board(request.user_id, request.name, request.description)
        return CreateNewMiroBoardResponse(board_id=result["id"])
    except Exception as e:
        return CreateNewMiroBoardResponse(error=f"Failed to create new board: {str(e)}")
