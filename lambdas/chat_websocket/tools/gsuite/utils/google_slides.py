import requests
from auth_utils import fetch_third_party_credentials
from tools.gsuite.utils.auth import refresh_access_token

BASE_URL = "https://slides.googleapis.com/v1/presentations"


def list_google_slides(user_id, retry=False):
    credentials = fetch_third_party_credentials(user_id, "gsuite")
    access_token = credentials.get("access_token")
    refresh_token = credentials.get("refresh_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    response = requests.get(
        "https://www.googleapis.com/drive/v3/files",
        headers=headers,
        params={
            "q": "mimeType='application/vnd.google-apps.presentation'",
            "fields": "files(id,name,createdTime,modifiedTime)",
        },
    )

    if response.status_code == 200:
        presentations = response.json().get("files", [])
        for presentation in presentations:
            presentation["url"] = (
                f"https://docs.google.com/presentation/d/{presentation['id']}"
            )
        return presentations
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return list_google_slides(user_id, retry=True)
    else:
        response.raise_for_status()


def get_google_slide_details(user_id, presentation_id, retry=False):
    credentials = fetch_third_party_credentials(user_id, "gsuite")
    access_token = credentials.get("access_token")
    refresh_token = credentials.get("refresh_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    response = requests.get(f"{BASE_URL}/{presentation_id}", headers=headers)

    if response.status_code == 200:
        presentation = response.json()
        return {
            "id": presentation.get("presentationId"),
            "title": presentation.get("title"),
            "url": f"https://docs.google.com/presentation/d/{presentation.get('presentationId')}",
            "locale": presentation.get("locale"),
            "createdTime": presentation.get("createdTime"),
            "modifiedTime": presentation.get("lastModifiedTime"),
            "slides": [
                {
                    "objectId": slide.get("objectId"),
                    "slideNumber": idx + 1,
                    "title": _extract_google_slide_title(slide),
                    "layout": slide.get("slideProperties", {}).get("layoutObjectId"),
                    "elements": slide.get("pageElements", []),
                }
                for idx, slide in enumerate(presentation.get("slides", []))
            ],
            "totalSlides": len(presentation.get("slides", [])),
            "pageSize": presentation.get("pageSize", {}),
            "masters": [
                {
                    "id": master.get("objectId"),
                    "name": master.get("layoutProperties", {}).get("name"),
                }
                for master in presentation.get("masters", [])
            ],
            "layouts": [
                {
                    "id": layout.get("objectId"),
                    "name": layout.get("layoutProperties", {}).get("name"),
                }
                for layout in presentation.get("layouts", [])
            ],
        }
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return get_google_slide_details(user_id, presentation_id, retry=True)
    else:
        response.raise_for_status()

def _extract_slide_element_details(element):
    print("here")
    print(element)
    """Helper function to extract details of a slide element"""
    if "image" in element:
        return {
            "type": "IMAGE",
            "url": element["image"].get("contentUrl"),
            "size": element.get("size", {}),
            "position": element.get("transform", {}),
        }
    elif "shape" in element and "text" in element["shape"]:
        return {
            "type": "TEXT_BOX",
            "text": _extract_google_slide_text(element),
            "shapeType": element["shape"].get("shapeType"),
        }
    # Add more cases for other types of elements (e.g., tables, charts) if needed
    return {"type": "UNKNOWN"}

def _extract_google_slide_title(slide):
    """Helper function to extract slide title from elements"""
    for element in slide.get("pageElements", []):
        if element.get("shape", {}).get("shapeType") == "TEXT_BOX":
            text = _extract_google_slide_text(element)
            if text:
                return text
    return None


def _extract_google_slide_text(element):
    """Helper function to extract text from an element"""
    if "shape" in element and "text" in element["shape"]:
        text_elements = element["shape"]["text"].get("textElements", [])
        return "".join(
            elem.get("textRun", {}).get("content", "")
            for elem in text_elements
            if "textRun" in elem
        )
    return None


def create_google_slide(user_id, title, subtitle, description, retry=False):
    credentials = fetch_third_party_credentials(user_id, "gsuite")
    access_token = credentials.get("access_token")
    refresh_token = credentials.get("refresh_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    # Create new presentation
    create_body = {"title": title}
    create_response = requests.post(BASE_URL, headers=headers, json=create_body)

    if create_response.status_code == 200:
        presentation_id = create_response.json()["presentationId"]

        # Update the first slide (which is created by default)
        slide_requests = [
            {
                "insertText": {
                    "objectId": "i0",  # Default ID for title placeholder in first slide
                    "text": title,
                }
            },
            {
                "insertText": {
                    "objectId": "i1",  # Default ID for body placeholder in first slide
                    "text": f"{subtitle}\n\n{description}",
                }
            },
        ]

        update_response = requests.post(
            f"{BASE_URL}/{presentation_id}:batchUpdate",
            headers=headers,
            json={"requests": slide_requests},
        )

        if update_response.status_code == 200:
            return {
                "presentationId": presentation_id,
                "title": title,
                "url": f"https://docs.google.com/presentation/d/{presentation_id}",
            }
        else:
            update_response.raise_for_status()
    elif create_response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return create_google_slide(
                user_id, title, subtitle, description, retry=True
            )
    else:
        create_response.raise_for_status()


def search_google_slides(user_id, query, retry=False):
    credentials = fetch_third_party_credentials(user_id, "gsuite")
    access_token = credentials.get("access_token")
    refresh_token = credentials.get("refresh_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    response = requests.get(
        "https://www.googleapis.com/drive/v3/files",
        headers=headers,
        params={
            "q": f"mimeType='application/vnd.google-apps.presentation' and fullText contains '{query}'",
            "fields": "files(id,name,createdTime,modifiedTime)",
        },
    )

    if response.status_code == 200:
        presentations = response.json().get("files", [])
        for presentation in presentations:
            presentation["url"] = (
                f"https://docs.google.com/presentation/d/{presentation['id']}"
            )
        return {"query": query, "count": len(presentations), "results": presentations}
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return search_google_slides(user_id, query, retry=True)
    else:
        response.raise_for_status()


# print(search_google_slides("jordan", "endgame"))
# print(
#     create_google_slide(
#         "jordan",
#         "Marvel Avengers again",
#         "thanos for the win",
#         "The movie was released in 2018",
#     )
# )
