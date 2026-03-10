from pydantic import BaseModel, Field
from .task import Task
from typing import List, Optional


class Plan(BaseModel):
    """Plan is represented as a list of steps/tasks"""

    steps: List[Task] = Field(
        description="different steps/tasks to follow, should be in sorted order. Don't include any thought process in this field."
    )
