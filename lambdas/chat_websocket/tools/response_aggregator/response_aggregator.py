import uuid
from langchain_core.tools import tool
from typing import Annotated
from llm_utils.gemini import GeminiPro1_5, query_gemini_pro_1_5
from tools.agent_loop_memory.retrieve_agent_loop_memory import (
    retrieve_agent_loop_memory,
)
from langchain_core.runnables import RunnableConfig


def get_citations(raw_memory: str) -> str:
    citations = []
    chunks = raw_memory.split("Chunk[")
    for chunk in chunks[1:]:  # Skip first empty chunk
        url_end = chunk.find("]")
        if url_end != -1:
            url = chunk[:url_end]
            citations.append(url)
    return ", ".join(citations)


@tool
def response_aggregator(
    query: Annotated[
        str,
        "The semantic search query to find similar content from vector embeddings in agent loop memory",
    ],
    config: RunnableConfig = None,
) -> str:
    """
    Performs semantic search using vector embeddings to find relevant information from agent loop memory.

    Args:
        query (str): The semantic search query to find similar content via vector similarity
            Example: "Find content semantically similar to: restaurants with outdoor seating"
    """
    resource_usage_tracker_id = config.get("configurable", {}).get(
        "resource_usage_tracker_id"
    )
    agent_loop_id = config.get("configurable", {}).get("agent_loop_id")
    print("Retrieving agent loop memory...", query, agent_loop_id)
    raw_memory = retrieve_agent_loop_memory(query, agent_loop_id)
    print("raw_memory: ", raw_memory)
    citations = get_citations(raw_memory)
    print("citations: ", citations)
    # Use Gemini to organize and summarize the retrieved information
    prompt = f"""
    Please analyze and organize the following information from vector db into a clear, 
    comprehensive summary. Include all details but present them in a more readable format:

    {raw_memory}
    """

    organized_response = (
        GeminiPro1_5(resource_usage_tracker_id=resource_usage_tracker_id)
        .invoke(prompt)
        .content
    )
    organized_response = organized_response + "\n\nCitations: " + citations
    return organized_response
