import requests
from typing import Optional, Dict, List, Any
import json
from auth_utils import fetch_third_party_credentials

MIRO_API_BASE_URL = "https://api.miro.com/v2"


def create_new_board(
    user_id: str, name: str, description: Optional[str] = None
) -> Dict:
    """
    Create a new Miro board for the given user.

    Args:
        user_id (str): The ID of the user.
        name (str): The name of the new board.
        description (Optional[str]): An optional description for the board.

    Returns:
        Dict: The created board information.
    """
    credentials = fetch_third_party_credentials(user_id, "miro")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    payload = {"name": name, "description": description}

    response = requests.post(
        f"{MIRO_API_BASE_URL}/boards", headers=headers, json=payload
    )
    response.raise_for_status()

    return response.json()


# print(create_new_board("jordan", "My second Board", "This is a test description"))


class AuthenticationError(Exception):
    """Raised when there's an authentication error with the Miro API."""

    pass

def fetch_all_boards(user_id: str) -> List[Dict]:
    """
    Fetch all existing Miro boards for the given user.

    Args:
        user_id (str): The ID of the user.

    Returns:
        List[Dict]: A list of all boards for the user.

    Raises:
        AuthenticationError: If the access token is invalid or expired.
        requests.exceptions.HTTPError: For other HTTP errors.
    """
    credentials = fetch_third_party_credentials(user_id, "miro")
    access_token = credentials.get("access_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    try:
        response = requests.get(f"{MIRO_API_BASE_URL}/boards", headers=headers)
        response.raise_for_status()
        return response.json()["data"]
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            raise AuthenticationError(
                "Invalid or expired Miro access token. Please re-authenticate."
            ) from e
        else:
            raise

def fetch_board_info(user_id: str, board_id: str) -> Dict:
    """
    Fetch information for a specific Miro board, including its items.

    Args:
        user_id (str): The ID of the user.
        board_id (str): The ID of the board to fetch information for.

    Returns:
        Dict: The board information, including its items.
    """
    credentials = fetch_third_party_credentials(user_id, "miro")
    access_token = credentials.get("access_token")
    print("access_token", access_token)
    client = MiroAPIClient(access_token)
    result = client.get_board_content(board_id)
    return result



class MiroAPIClient:
    def __init__(self, access_token: str):
        """Initialize Miro API client with access token."""
        self.base_url = MIRO_API_BASE_URL
        self.headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {access_token}"
        }

    def _make_request(self, endpoint: str, method: str = "GET", params: Dict = None) -> Optional[Dict]:
        """Make an API request and handle errors."""
        try:
            url = f"{self.base_url}{endpoint}"
            response = requests.request(method, url, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API request failed: {str(e)}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response: {e.response.text}")
            return None

    def get_detailed_item(self, board_id: str, item: Dict) -> Dict:
        """Fetch detailed content for a specific item based on its type."""
        item_id = item.get("id")
        item_type = item.get("type", "unknown")
        endpoint_mapping = {
            "app_card": f"/boards/{board_id}/app_cards/{item_id}",
            "card": f"/boards/{board_id}/cards/{item_id}",
            "connector": f"/boards/{board_id}/connectors/{item_id}",
            "document": f"/boards/{board_id}/documents/{item_id}",
            "embed": f"/boards/{board_id}/embeds/{item_id}",
            "frame": f"/boards/{board_id}/frames/{item_id}",
            "image": f"/boards/{board_id}/images/{item_id}",
            "shape": f"/boards/{board_id}/shapes/{item_id}",  # Shape may or may not have a valid endpoint
            "sticky_note": f"/boards/{board_id}/sticky_notes/{item_id}",
            "text": f"/boards/{board_id}/texts/{item_id}"
        }

        endpoint = endpoint_mapping.get(item_type)
        if endpoint:
            try:
                return self._make_request(endpoint) or {}
            except Exception as e:
                print(f"Error fetching detailed content for item {item_id} ({item_type}): {str(e)}")
                return {}  # Return an empty dictionary in case of failure
        return {}  # Return an empty dictionary for unsupported types

    def get_item_content(self, board_id: str, item: Dict) -> Dict:
        """Extract detailed content based on item type."""
        detailed_item = self.get_detailed_item(board_id, item)
        if(len(detailed_item) == 0):
            item_type = item.get("type", "unknown")
            content = {
                "id": item.get("id"),
                "type": item_type,
                "created_at": item.get("createdAt"),
                "modified_at": item.get("modifiedAt"),
                "created_by": item.get("createdBy", {}).get("name"),
                "position": item.get("position", {}),
                "geometry": item.get("geometry", {})
            }
            return content
        else: return detailed_item
        
        

    def get_board_content(self, board_id: str) -> Dict[str, Any]:
        """Get all content from a Miro board including detailed item contents."""
        board_info = self._make_request(f"/boards/{board_id}")
        
        if not board_info:
            return {"error": "Failed to fetch board information"}
        
        # Get all items with pagination
        all_items = []
        cursor = None

        while True:
            params = {"limit": 50}
            if cursor:
                params["cursor"] = cursor

            response = self._make_request(f"/boards/{board_id}/items", params=params)
            if not response:
                break

            items = response.get("data", [])
            
            all_items.extend(items)

            cursor = response.get("cursor")
            if not cursor:
                break
        
        print(len(all_items))
        # Process items with detailed content
        processed_items  = []

        for item in all_items:
            content = self.get_item_content(board_id, item)
            processed_items.append(content)
        return processed_items    

# def main():
#     ACCESS_TOKEN = "eyJtaXJvLm9yaWdpbiI6ImV1MDEifQ_dJhcypZ8iC-WQb7ZbF4Ruo-XHIc"
#     BOARD_ID = "uXjVLzzNfRE="

#     client = MiroAPIClient(ACCESS_TOKEN)
#     result = client.get_board_content(BOARD_ID)
#     # Save full JSON output to a file
#     with open('miro_board_content.json', 'w', encoding='utf-8') as f:
#         json.dump(result, f, indent=2, ensure_ascii=False)


# if __name__ == "__main__":
#     main()
