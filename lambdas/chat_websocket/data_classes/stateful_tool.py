from langchain.tools import BaseTool
from typing import Optional

class BaseStatefulTool(BaseTool):
    shared_state: Optional[dict] = None  # Define Pydantic fields

    def __init__(self, name: str, description: str, shared_state=None):
        super().__init__(name=name, description=description)
        self.shared_state = shared_state

    def _run(self, *args, **kwargs):
        raise NotImplementedError("You must implement `_run` in subclasses.")

    async def _arun(self, *args, **kwargs):
        raise NotImplementedError("You must implement `_arun` in subclasses.")