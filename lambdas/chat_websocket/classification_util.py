from llm_config import get_llm
from data_classes.task_type import TaskType
from data_classes.detail_intent import DetailIntent
from typing import List, Dict, Tuple
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field


class TaskClassification(BaseModel):
    task_type: TaskType = Field(description="The type of task")
    detail_intent: DetailIntent = Field(description="The detail intent")


def _get_enum_descriptions(enum_class) -> str:
    descriptions = []
    for item in enum_class:
        descriptions.append(f"- {item.value}: {item.description}")
    return "\n".join(descriptions)


async def classify_task_and_intent(
    user_message: str, existing_messages_summary: str, resource_usage_tracker_id: str
) -> TaskClassification:
    """Classifies the task and intent of the user message"""
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)

    parser = PydanticOutputParser(pydantic_object=TaskClassification)

    task_type_descriptions = _get_enum_descriptions(TaskType)
    detail_intent_descriptions = _get_enum_descriptions(DetailIntent)

    prompt = f"""Given the following user message and conversation history, classify:

            1. The type of task. Available task types with descriptions:
            {task_type_descriptions}

            2. The desired level of detail in the response. Available detail levels with descriptions:
            {detail_intent_descriptions}

            User message: {user_message}
            Previous messages summary: {existing_messages_summary}
            """

    output = await llm.with_structured_output(TaskClassification).ainvoke(prompt)

    return output
