from enum import Enum

class TaskType(Enum):
    """Enum representing different types of tasks"""
    CODE_GENERATION = "code_generation"
    GENERAL_TASK = "general_task"

    @property
    def description(self):
        """Returns the description for the task type"""
        if self == TaskType.CODE_GENERATION:
            return "Tasks related to generating, executing and debugging code across programming languages"
        elif self == TaskType.GENERAL_TASK:
            return "General purpose tasks which are not covered by any other task type"
        else:
            raise ValueError(f"Invalid task type: {self}")

