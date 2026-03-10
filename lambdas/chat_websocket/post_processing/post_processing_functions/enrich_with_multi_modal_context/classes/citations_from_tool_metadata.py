from pydantic import BaseModel
from typing import List


class CitationsFromToolMetadata(BaseModel):
    citations: List[str]

    class Config:
        arbitrary_types_allowed = True
