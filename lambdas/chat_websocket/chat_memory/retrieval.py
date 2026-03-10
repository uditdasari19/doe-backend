from zep_cloud.client import Zep

from chat_memory.config import ZEP_CLOUD_KEY


def retrieve_relevant_facts(user_id: str, search_query: str) -> str:
    """
    This function retrieves relevant facts from the long term memory associated with the past conversations of the user.

    Parameters:
        user_id (str): A unique identifier to identify the current user involved in this conversation.
        seatch_query (str): The facts retrieved will be relevant to this search query.

    Returns:
        facts (str): List of facts each separated by a new line.
    """
    client = Zep(
        api_key=ZEP_CLOUD_KEY,
    )
    print("search_query:", search_query)
    session_search_response = client.memory.search_sessions(
        text=search_query, search_scope="facts", user_id=user_id
    )
    print("session_search_response: ", session_search_response)

    if session_search_response.results is None:
        return ""

    facts = [
        result.fact.fact
        for result in session_search_response.results
        if result.fact is not None
    ]
    return "\n".join(facts)


def retrieve_relevant_summary(user_id: str, search_query: str) -> str:
    """
    This function retrieves relevant summary from the long term memory associated with the past conversations of the user.

    Parameters:
        user_id (str): A unique identifier to identify the current user involved in this conversation.
        seatch_query (str): The facts retrieved will be relevant to this search query.

    Returns:
        facts (str): List of summaries each separated by a new line.
    """
    client = Zep(
        api_key=ZEP_CLOUD_KEY,
    )
    print("search_query:", search_query)
    print("user_id", user_id)
    session_search_response = client.memory.search_sessions(
        text=search_query, search_scope="summary", user_id=user_id
    )
    # print("session_search_response: ", session_search_response)

    if session_search_response.results is None:
        return ""

    summaries = [
        result.summary.content
        for result in session_search_response.results
        if result.summary is not None
    ]
    return "\n".join(summaries)
