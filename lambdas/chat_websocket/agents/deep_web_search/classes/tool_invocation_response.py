from typing import Literal, Optional

from pydantic import BaseModel


class ToolInvocationResponse(BaseModel):
    type: Literal["search", "explore"]
    url: Optional[str] = None
    topic: Optional[str] = None
    sublinks: list[str] = []  # Will only contain URLs
    exploration_summary: Optional[str] = None
