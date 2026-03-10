from typing import Optional
from langchain_core.tools import tool
from llm_config import get_llm, ModelName
from langchain_core.runnables import RunnableConfig

from llm_utils.o1_preview import query_o1_preview


@tool
async def answer_complex_reasoning_question(query: str, config: RunnableConfig = None) -> str:
    """
    Answer a complex reasoning question.

    Args:
        query (str): The complex reasoning question to be answered.
    Returns:
        str: The answer to the complex reasoning question.

    Examples:
        >>> answer_complex_reasoning_question("What are the potential long-term effects of climate change on global agriculture?")
        "Climate change could have several long-term effects on global agriculture, including..."

        >>> answer_complex_reasoning_question("Explain the concept of quantum entanglement and its implications for quantum computing.")
        "Quantum entanglement is a phenomenon where two or more particles become interconnected in such a way that..."
    """
    print("Calling tool answer_complex_reasoning_question with query: ", query)
    try:
        resource_usage_tracker_id = config.get("configurable", {}).get(
            "resource_usage_tracker_id"
        )
        result = await get_llm(
            model=ModelName.OPENAI_LATEST,
            reasoning_effort="high",
            resource_usage_tracker_id=resource_usage_tracker_id,
        ).ainvoke(query)
        print("response from open AI LATEST: ", result)
        return result
    except Exception as e:
        print("Error processing complex question: ", str(e))
        return f"Error processing complex question: {str(e)}"


# print(answer_complex_reasoning_question("What are the potential socioeconomic, environmental, and geopolitical implications of transitioning from fossil fuels to renewable energy sources globally over the next 50 years, considering factors like technological advancement, international cooperation, wealth inequality, and climate change mitigation efforts?"))
