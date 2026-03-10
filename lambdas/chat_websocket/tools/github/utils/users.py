import requests
from auth_utils import fetch_third_party_credentials

BASE_URL = "https://api.github.com/user"


def get_authenticated_user(user_id):
    """
    Get the authenticated user's information.

    Parameters:
    - user_id: The user ID to fetch credentials.

    Returns:
    - A dictionary with the status and the user profile information.
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json",
    }

    response = requests.get(BASE_URL, headers=headers)

    if response.status_code == 200:
        user_data = response.json()
        return {
            "status": "success",
            "user": user_data,
        }
    else:
        response.raise_for_status()


def update_authenticated_user(user_id, name=None, email=None, blog=None,
                              twitter_username=None, company=None, location=None,
                              hireable=None, bio=None):
    """
    Update the authenticated user's profile information.

    Parameters:
    - user_id: The user ID to fetch credentials.
    - name: The new name of the user (optional).
    - email: The new email of the user (optional).
    - blog: The new blog URL of the user (optional).
    - twitter_username: The new Twitter username of the user (optional).
    - company: The new company of the user (optional).
    - location: The new location of the user (optional).
    - hireable: The new hiring availability of the user (optional).
    - bio: The new biography of the user (optional).

    Returns:
    - A dictionary with the status and the updated user profile information.
    """
    credentials = fetch_third_party_credentials(user_id, "github")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json",
    }

    data = {
        "name": name,
        "email": email,
        "blog": blog,
        "twitter_username": twitter_username,
        "company": company,
        "location": location,
        "hireable": hireable,
        "bio": bio,
    }

    data = {key: value for key, value in data.items() if value is not None}

    response = requests.patch(BASE_URL, headers=headers, json=data)

    if response.status_code == 200:
        user_data = response.json()
        return {
            "status": "success",
            "user": user_data,
        }
    else:
        response.raise_for_status()
