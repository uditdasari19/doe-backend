import requests
from auth_utils import fetch_third_party_credentials

BASE_URL = "https://gitlab.com/api/v4"


def get_authenticated_user(user_id):
    """
    Get the authenticated user's information from GitLab.

    Parameters:
    - user_id: The user ID to fetch credentials.

    Returns:
    - A dictionary with the status and the user profile information.
    """
    credentials = fetch_third_party_credentials(user_id, "gitlab")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    url = f"{BASE_URL}/user"
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        user_data = response.json()
        return {
            "status": "success",
            "user": user_data,
        }
    else:
        response.raise_for_status()
