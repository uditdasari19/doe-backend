from pydantic import BaseModel


class Task(BaseModel):
    """Representation of a step/task: The task and the agent who will do the task"""

    agent_name: str
    agent_task: str
