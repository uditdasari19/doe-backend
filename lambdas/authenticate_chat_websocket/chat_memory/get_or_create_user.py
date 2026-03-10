import uuid

from zep_cloud.client import Zep
from chat_memory.config import ZEP_CLOUD_KEY
from zep_cloud.errors import not_found_error


def get_or_create_user(user_id: str):
    """
    This function creates a new user with given user_id in Zep if not already created and returns the user.

    Parameters:
        user_id (str): A unique identifier to identify the user in Zep.
    """
    client = Zep(
        api_key=ZEP_CLOUD_KEY,
    )
    try:
        user = client.user.get(user_id)
        return user
    except not_found_error.NotFoundError as e:
        # Create a new user with this id if it not found.
        print(f"User with ID {user_id} not found. Create a new user with this id.")
        user = client.user.add(user_id=user_id)
        return user
