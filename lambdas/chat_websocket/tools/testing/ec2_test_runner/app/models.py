from typing import List
from datetime import datetime
from pydantic import BaseModel

class TestExecutionResult(BaseModel):
    step_action: str
    execution_succeeded: str
    error: str
    agent_history_path: str | None = None
    conversation: str