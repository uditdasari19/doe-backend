from typing import Optional
from langchain_core.tools import tool
from llm_config import get_llm, ModelName
from llm_utils.o1_mini import query_o1_mini
from langchain_core.runnables import RunnableConfig


@tool
async def answer_simple_reasoning_question(
    query: str, config: RunnableConfig = None
) -> str:
    """
    Answer a simple reasoning question.

    Args:
        query (str): The simple reasoning question to be answered.
            Example: "What is the capital of France?"

    Returns:
        str: The answer to the simple reasoning question or an error message.
            Example success: "The capital of France is Paris."
            Example error: "Failed to process the question. Please try again."

    """
    print("Calling tool answer_simple_reasoning_question with query: ", query)
    try:
        resource_usage_tracker_id = config.get("configurable", {}).get(
            "resource_usage_tracker_id"
        )
        result = await get_llm(
            model=ModelName.OPENAI_MINI_LATEST,
            reasoning_effort="medium",
            resource_usage_tracker_id=resource_usage_tracker_id,
        ).ainvoke(query)
        print("response from openai mini: ", result)
        return result
    except Exception as e:
        print("Error processing simple question: ", str(e))
        return f"Error processing question: {str(e)}"


# print(answer_simple_reasoning_question("What is the capital of France?"))
