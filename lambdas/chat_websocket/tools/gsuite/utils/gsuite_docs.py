import requests
from auth_utils import fetch_third_party_credentials
from tools.gsuite.utils.auth import refresh_access_token

BASE_URL = "https://docs.googleapis.com/v1"
DRIVE_URL = "https://www.googleapis.com/drive/v3"


def get_access_token(user_id):
    credentials = fetch_third_party_credentials(user_id, "gsuite")
    return credentials.get("access_token"), credentials.get("refresh_token")


def fetch_google_doc_info(user_id, doc_id, retry=False):
    access_token, refresh_token = get_access_token(user_id)
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    response = requests.get(f"{BASE_URL}/documents/{doc_id}", headers=headers)
    if response.status_code == 200:
        doc_info = response.json()
        print(doc_info)
        content = []
        if "body" in doc_info and "content" in doc_info["body"]:
            for item in doc_info["body"]["content"]:
                content.append(item)
        return {
            "title": doc_info.get("title", None),
            "documentId": doc_info.get("documentId", None),
            "documentStyle": doc_info.get("documentStyle", None),
            "namedStyles": doc_info.get("namedStyles", None),
            "revisionId": doc_info.get("revisionId", None),
            "content": doc_info.get("body", {}).get("content", None),
            "inlineObjects": doc_info.get("inlineObjects", {})
        }
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return fetch_google_doc_info(user_id, doc_id, retry=True)
    else:
        response.raise_for_status()


def create_new_google_doc(user_id, title, content="", retry=False):
    access_token, refresh_token = get_access_token(user_id)
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    body = {"title": title}
    response = requests.post(f"{BASE_URL}/documents", headers=headers, json=body)
    if response.status_code == 200:
        new_doc = response.json()
        doc_id = new_doc.get("documentId")

        # Add content to the document
        if content:
            edit_request = {
                "requests": [
                    {"insertText": {"location": {"index": 1}, "text": content}}
                ]
            }
            edit_response = requests.post(
                f"{BASE_URL}/documents/{doc_id}:batchUpdate",
                headers=headers,
                json=edit_request,
            )
            if edit_response.status_code != 200:
                print(f"Failed to add content: {edit_response.text}")

        return {
            "documentId": doc_id,
            "title": new_doc.get("title", None),
            "url": new_doc.get("url", None),
        }
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return create_new_google_doc(user_id, title, content, retry=True)
    else:
        response.raise_for_status()


def search_google_docs(user_id, query, retry=False):
    access_token, refresh_token = get_access_token(user_id)
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    params = {
        "q": f"fullText contains '{query}' and mimeType='application/vnd.google-apps.document'",
        "fields": "files(id, name)",
    }
    response = requests.get(f"{DRIVE_URL}/files", headers=headers, params=params)
    if response.status_code == 200:
        return response.json().get("files", [])
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return search_google_docs(user_id, query, retry=True)
    else:
        response.raise_for_status()


# Example usage:
# print(get_all_docs("jordan"))
# doc_info = get_doc_info("jordan", "10xD9q1AfNfdiftCWH4oJq4-GQocxnveC8lOnbgsVHIM")
# print("doc_info", doc_info)
# new_doc = create_new_doc("jordan", "Coach backpack", "It is a wonderful bag")
# print("new_doc", new_doc)
# search_results = search_docs("jordan", "iphone")
# print("search_results", search_results)
