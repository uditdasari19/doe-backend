from langchain_core.prompts import ChatPromptTemplate
from llm_config import get_llm, ModelName


async def create_brief_summary(text, resource_usage_tracker_id: str) -> str:
    """Creates a brief, concise summary of the given text using LLM.

    Args:
        text: The information to summarize

    Returns:
        A brief summary of the input information
    """

    prompt = ChatPromptTemplate.from_template(
        """Create a brief, focused summary of the following information. 
        Be concise and capture only the key points.
        
        Text to summarize:
        {text}
        
        Summary:"""
    )

    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)
    chain = prompt | llm

    summary = await chain.ainvoke({"text": text})
    return summary


async def create_brief_summary_low_latency(text, resource_usage_tracker_id: str) -> str:
    """Creates a brief, concise summary of the given text using LLM.

    Args:
        text: The information to summarize

    Returns:
        A brief summary of the input information
    """

    prompt = ChatPromptTemplate.from_template(
        """Create a brief, focused summary of the following information. 
        Be concise and capture only the key points.
        
        Text to summarize:
        {text}
        
        Summary:"""
    )

    llm = get_llm(
        model=ModelName.OPENAI_MINI_LATEST,
        resource_usage_tracker_id=resource_usage_tracker_id,
    )
    chain = prompt | llm

    summary = await chain.ainvoke({"text": text})
    return summary
