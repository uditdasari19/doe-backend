import uuid
from langchain_core.prompts import ChatPromptTemplate

from data_classes.response_detail_level import ResponseDetailLevel
from llm_config import get_llm

DESCRIPTION = ChatPromptTemplate.from_template(
    """Analyze the given user query and existing messages to determine if a detailed response is required.

    User Query: {user_query}

    Existing Messages:
    {existing_messages}

    Consider the following:
    1. Does the query ask for in-depth information or explanations?
    2. Is the user seeking comprehensive details on a topic?
    3. Does the query imply a need for a thorough answer?
    4. Do the existing messages provide context that suggests a detailed response is needed?
    5. Does the user asks to return or run code? If so, it implies a need for a detailed response.

    Based on your analysis, determine if the response should be detailed or not.
    Return True if a detailed response is required, and False if a brief response would suffice.

    Remember, you are only determining the detail level, not providing the actual response.
    """
)

llm = get_llm(resource_usage_tracker_id=uuid.uuid4())

response_detail_level_indicator = llm.with_structured_output(ResponseDetailLevel)


# Example of how to call this with an input
def get_response_detail_level(
    user_query: str, existing_messages: list
) -> ResponseDetailLevel:
    response_detail_level_chain = DESCRIPTION | response_detail_level_indicator
    response = response_detail_level_chain.invoke(
        {"user_query": user_query, "existing_messages": existing_messages}
    )
    return response.is_detailed


# # Usage example:
# user_input = "Can you brief me on the latest trends in AI?"
# existing_messages = [
#     {"role": "user", "content": "Tell me about artificial intelligence."},
#     {"role": "assistant", "content": "Artificial Intelligence (AI) refers to..."}
# ]
# detail_level = get_response_detail_level(user_input, existing_messages)
# print(f"Detailed response required: {detail_level.is_detailed}")
