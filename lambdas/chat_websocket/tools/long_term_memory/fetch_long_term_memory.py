from typing import Annotated, List
from langchain_core.tools import tool
from langchain_core.runnables.config import RunnableConfig

from chat_memory.retrieval import retrieve_relevant_facts, retrieve_relevant_summary


@tool
def fetch_long_term_memory(
    user_id: Annotated[str, "The id of the user whose past context should be fetched."],
    query: Annotated[str, "The fetched context has to be relevant to the query."],
    config: RunnableConfig = None
):
    """
    Use this to fetch context relevant to the given query from the past conversations of the user.
    """
    facts = retrieve_relevant_facts(user_id=user_id, search_query=query)
    summaries = retrieve_relevant_summary(user_id=user_id, search_query=query)
    return f"""
            Facts: 
            {facts}

            Summaries: 
            {summaries}
            """
