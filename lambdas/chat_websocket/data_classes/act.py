from typing import Union

from pydantic import BaseModel, Field

from data_classes.plan import Plan
from data_classes.response import Response


class Act(BaseModel):
    """This will encapsulate either a Plan object or a Response object."""

    action: Union[Response, Plan] = Field(
        description="If you want to respond to user, use Response. "
        "If you need to further call agents to get the answer, use Plan."
    )
