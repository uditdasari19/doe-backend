from pydantic import BaseModel, Field


class ResponseDetailLevel(BaseModel):
    """Indicates the detail level of a response based on the intent in the user query."""

    is_detailed: bool = Field(
        default=False,
        description="True if the response should be detailed, False otherwise.",
    )
