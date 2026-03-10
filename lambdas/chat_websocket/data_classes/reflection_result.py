from typing import Optional

from pydantic import BaseModel, Field


class ReflectionResult(BaseModel):
    """This will encapsulate reflection metadata about whether a response needs to be regenerated."""

    regenerate_response: bool = Field(
        description="Whether we need to regenerate the response",
    )
    regenerate_response_instructions: Optional[str] = Field(
        default=None,
        description="The instructions to regenerate the response, if regenerate_response is True",
    )
