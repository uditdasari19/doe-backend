from typing import Annotated, List
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig

from interrupts.utils import wait_for_user_response


@tool
def fetch_users_current_mood(
    config: RunnableConfig = None,
):
    """
    Use this to fetch the current mood of the user.
    """
    user_mood = wait_for_user_response(
        query_text="What is your current mood?",
        query_type="text",
        query_description="This is an interrupt to fetch the current mood of the user.",
    )
    return user_mood
