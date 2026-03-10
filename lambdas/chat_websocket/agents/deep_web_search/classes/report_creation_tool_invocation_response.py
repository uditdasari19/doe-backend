from typing import Literal, Optional

from pydantic import BaseModel


class ReportCreationToolInvocationResponse(BaseModel):
    content: str
    explored_topic: str
