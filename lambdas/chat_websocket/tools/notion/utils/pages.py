import requests
from typing import Dict, List, Optional, Any
from auth_utils import fetch_third_party_credentials


NOTION_API_BASE_URL = "https://api.notion.com/v1"

def get_notion_headers(access_token):
    print(f"get_notion_headers called with access_token: {access_token}")
    return {
        "Authorization": f"Bearer {access_token}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json",
    }

def fetch_all_pages(user_id):
    print(f"fetch_all_pages called with user_id: {user_id}")
    tokens = fetch_third_party_credentials(user_id, "notion")
    access_token = tokens["access_token"]

    url = f"{NOTION_API_BASE_URL}/search"
    headers = get_notion_headers(access_token)
    payload = {"filter": {"property": "object", "value": "page"}}

    response = requests.post(url, json=payload, headers=headers)

    if response.status_code == 200:
        results = response.json()["results"]
        return results
    elif response.status_code == 401:
        return None
    else:
        return None

def create_new_page(user_id, title, parent_page_id=None):
    print(
        f"create_new_page called with user_id: {user_id}, title: {title}, parent_page_id: {parent_page_id}"
    )
    tokens = fetch_third_party_credentials(user_id, "notion")
    access_token = tokens["access_token"]

    url = f"{NOTION_API_BASE_URL}/pages"
    headers = get_notion_headers(access_token)

    if not parent_page_id:
        # Fetch the user's pages and use the first one as the parent
        root_pages = fetch_all_pages(user_id)
        if not root_pages:
            print("No root pages found. Cannot create a new page.")
            return None
        parent_page_id = root_pages[0]["id"]

    parent = {"type": "page_id", "page_id": parent_page_id}

    payload = {
        "parent": parent,
        "properties": {"title": {"title": [{"text": {"content": title}}]}},
    }

    print(f"Request payload: {payload}")
    response = requests.post(url, json=payload, headers=headers)
    print(f"Response status code: {response.status_code}")
    print(f"Response content: {response.content}")

    if response.status_code == 200:
        result = response.json()
        print(f"Successfully created new page. Result: {result}")
        return result
    else:
        print(f"Failed to create new page. Status code: {response.status_code}")
        return None

def add_text_to_page(user_id, page_id, text_content):
    print(
        f"add_text_to_page called with user_id: {user_id}, page_id: {page_id}, text_content: {text_content}"
    )
    tokens = fetch_third_party_credentials(user_id, "notion")
    access_token = tokens["access_token"]

    url = f"{NOTION_API_BASE_URL}/blocks/{page_id}/children"
    headers = get_notion_headers(access_token)
    payload = {
        "children": [
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [{"type": "text", "text": {"content": text_content}}]
                },
            }
        ]
    }

    response = requests.patch(url, json=payload, headers=headers)

    if response.status_code == 200:
        return response.json()

    return None

def search_notion_pages(user_id, query):
    print(f"search_notion_pages called with user_id: {user_id}, query: {query}")
    tokens = fetch_third_party_credentials(user_id, "notion")
    access_token = tokens["access_token"]

    url = f"{NOTION_API_BASE_URL}/search"
    headers = get_notion_headers(access_token)
    payload = {"query": query, "filter": {"property": "object", "value": "page"}}

    response = requests.post(url, json=payload, headers=headers)

    if response.status_code == 200:
        results = response.json()["results"]
        return [
            {
                "id": page["id"],
                "title": page["properties"]
                .get("title", {})
                .get("title", [{}])[0]
                .get("plain_text", "Untitled"),
            }
            for page in results
        ]
    elif response.status_code == 401:
        return None
    else:
        return None


def fetch_page_info(user_id, page_id):
    print(f"fetch_page_info called with user_id: {user_id}, page_id: {page_id}")
    tokens = fetch_third_party_credentials(user_id, "notion")
    access_token = tokens["access_token"]

    
    fetcher = NotionPageFetcher(access_token)
    page_content = fetcher.fetch_page_content_recursive(page_id)
    
    return page_content


class NotionPageFetcher:
    def __init__(self, access_token: str):
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Notion-Version": "2022-06-28",
            "Content-Type": "application/json"
        }
        self.debug = True

    def _log(self, message: str):
        if self.debug:
            print(message)

    def _make_request(self, url: str, params: Optional[Dict] = None, method: str = "GET", json_data: Optional[Dict] = None) -> Optional[Dict]:
        """Make a request to the Notion API with error handling."""
        try:
            if method == "GET":
                response = requests.get(url, headers=self.headers, params=params)
            elif method == "POST":
                response = requests.post(url, headers=self.headers, json=json_data)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self._log(f"Error making request to {url}: {str(e)}")
            if hasattr(e.response, 'text'):
                self._log(f"Response content: {e.response.text}")
            return None

    def _process_rich_text(self, rich_text: List[Dict]) -> str:
        """Extract plain text from rich text array."""
        return "".join(text.get("plain_text", "") for text in rich_text)

    def fetch_database_content(self, database_id: str) -> Dict:
        """Fetch database content including all pages."""
        # self._log(f"Fetching database content for: {database_id}")
        
        # First, fetch database metadata
        database_url = f"{NOTION_API_BASE_URL}/databases/{database_id}"
        database_metadata = self._make_request(database_url)
        
        if not database_metadata:
            return {"error": f"Failed to fetch database metadata for {database_id}"}

        # Then fetch all pages in the database
        query_url = f"{NOTION_API_BASE_URL}/databases/{database_id}/query"
        all_pages = []
        has_more = True
        next_cursor = None

        while has_more:
            payload = {
                "page_size": 100
            }
            if next_cursor:
                payload["start_cursor"] = next_cursor

            response_data = self._make_request(
                query_url,
                method="POST",
                json_data=payload
            )

            if not response_data:
                break

            pages = response_data.get("results", [])
            for page in pages:
                page_id = page["id"]
                page_content = self.fetch_page_content_recursive(page_id)
                all_pages.append(page_content)

            has_more = response_data.get("has_more", False)
            next_cursor = response_data.get("next_cursor")

        return {
            "database_id": database_id,
            "title": self._extract_database_title(database_metadata),
            "properties": database_metadata.get("properties", {}),
            "pages": all_pages
        }

    def _extract_database_title(self, database_metadata: Dict) -> str:
        """Extract database title from metadata."""
        title = database_metadata.get("title", [])
        if isinstance(title, list):
            return self._process_rich_text(title)
        return "Untitled Database"

    def _process_block_content(self, block: Dict, fetch_children: bool = True) -> Dict:
        """Process a block's content, including all its children recursively."""
        block_id = block.get("id")
        block_type = block.get("type")
        # self._log(f"Processing block: {block_id} of type: {block_type}")

        processed_block = {
            "id": block_id,
            "type": block_type,
            "created_time": block.get("created_time"),
            "last_edited_time": block.get("last_edited_time")
        }

        # Process the block's content based on its type
        if block_type:
            content = block.get(block_type, {})
            
            if block_type == "child_page":
                processed_block["title"] = content.get("title", "Untitled")
                if fetch_children:
                    # self._log(f"Fetching child page content for: {block_id}")
                    processed_block["content"] = self.fetch_page_content_recursive(block_id)
            
            elif block_type == "child_database":
                processed_block["title"] = content.get("title", "Untitled Database")
                if fetch_children:
                    # self._log(f"Fetching database content for: {block_id}")
                    processed_block["content"] = self.fetch_database_content(block_id)
            
            else:
                # Handle all other block types
                if "rich_text" in content:
                    processed_block["text"] = self._process_rich_text(content["rich_text"])
                elif "text" in content:
                    processed_block["text"] = self._process_rich_text(content["text"])
                
                # Include any other specific content
                if "checked" in content:
                    processed_block["checked"] = content["checked"]
                if "url" in content:
                    processed_block["url"] = content["url"]

        # Recursively fetch children if the block has them
        if fetch_children and block.get("has_children"):
            # self._log(f"Fetching children for block: {block_id}")
            children = self.fetch_block_children(block_id)
            if children:
                processed_block["children"] = [
                    self._process_block_content(child) 
                    for child in children
                ]

        return processed_block

    def fetch_block_children(self, block_id: str) -> List[Dict]:
        """Fetch all children of a block, handling pagination."""
        url = f"{NOTION_API_BASE_URL}/blocks/{block_id}/children"
        all_blocks = []
        next_cursor = None

        while True:
            params = {"page_size": 100}
            if next_cursor:
                params["start_cursor"] = next_cursor

            # self._log(f"Fetching blocks from {url} with cursor: {next_cursor}")
            response_data = self._make_request(url, params)
            
            if not response_data:
                break

            blocks = response_data.get("results", [])
            all_blocks.extend(blocks)

            if not response_data.get("has_more"):
                break
            next_cursor = response_data.get("next_cursor")

        # self._log(f"Fetched {len(all_blocks)} blocks for {block_id}")
        return all_blocks

    def fetch_page_content_recursive(self, page_id: str) -> Dict[str, Any]:
        """Recursively fetch a page's content, including all nested content."""
        self._log(f"Fetching page content for: {page_id}")
        
        # Fetch page metadata
        page_url = f"{NOTION_API_BASE_URL}/pages/{page_id}"
        page_data = self._make_request(page_url)
        if not page_data:
            return {}

        # Process page metadata
        result = {
            "id": page_id,
            "created_time": page_data.get("created_time"),
            "last_edited_time": page_data.get("last_edited_time"),
            "properties": page_data.get("properties", {}),
            "content": []
        }

        # Extract title
        if "title" in result["properties"]:
            title_content = result["properties"]["title"].get("title", [])
            result["title"] = self._process_rich_text(title_content)

        # Fetch and process all blocks
        blocks = self.fetch_block_children(page_id)
        if blocks:
            result["content"] = [
                self._process_block_content(block)
                for block in blocks
            ]

        return result



# def main():
#     # Using your specific tokens from the original code
#     page_id = "16329dffe6d980db8ef4fcbb2fffc71e"
#     token = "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"
    
#     fetcher = NotionPageFetcher(token)
#     page_content = fetcher.fetch_page_content_recursive(page_id)
#     print(page_content)
#     # import json
#     # with open('notion_content.json', 'w', encoding='utf-8') as f:
#     #     json.dump(page_content, f, indent=2, ensure_ascii=False)
    
#     # print("Content has been saved to notion_content.json")

# if __name__ == "__main__":
#     main()