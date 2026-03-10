from typing import Literal, Optional, TypedDict

from pydantic import BaseModel


class NextStep(BaseModel):
    stop_exploration: bool
    exploration_type: Optional[Literal["search", "explore"]] = None
    url: Optional[str] = None
    topic: Optional[str] = None
    reason_for_more_exploration: Optional[str] = None
    reason_for_stopping_exploration: Optional[str] = None
