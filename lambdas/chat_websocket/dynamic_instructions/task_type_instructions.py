from data_classes.task_type import TaskType
from agents.main_agent import AGENT_NAME as MAIN_AGENT_NAME
from agents_as_tools.info_agent import AGENT_NAME as INFO_AGENT_NAME
from agents_as_tools.memory_agent import AGENT_NAME as MEMORY_AGENT_NAME
from agents_as_tools.smart_agent import AGENT_NAME as SMART_AGENT_NAME

from agents.prompts.dynamic_instructions.main_agent import (
    CODE_GENERATION_INSTRUCTIONS as MAIN_AGENT_CODE_GENERATION_INSTRUCTIONS,
)
from agents.prompts.dynamic_instructions.smart_agent import (
    CODE_GENERATION_INSTRUCTIONS as SMART_AGENT_CODE_GENERATION_INSTRUCTIONS,
)


def get_task_type_instructions(task_type: TaskType):
    if task_type == TaskType.CODE_GENERATION:
        return {
            MAIN_AGENT_NAME: MAIN_AGENT_CODE_GENERATION_INSTRUCTIONS,
            SMART_AGENT_NAME: SMART_AGENT_CODE_GENERATION_INSTRUCTIONS,
        }
    elif task_type == TaskType.GENERAL_TASK:
        return {}
    else:
        raise ValueError(f"Invalid task type: {task_type}")
