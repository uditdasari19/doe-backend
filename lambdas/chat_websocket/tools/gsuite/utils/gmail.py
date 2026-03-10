import requests
from auth_utils import fetch_third_party_credentials
from tools.gsuite.utils.auth import refresh_access_token

BASE_URL = "https://gmail.googleapis.com/gmail/v1/users/me"


def decode_body(payload):
    import base64

    def decode_part(part):
        if "body" in part and part["body"].get("data"):
            return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8")
        return ""

    if "body" in payload and payload["body"].get("data"):
        return decode_part(payload)
    elif "parts" in payload:
        text_part = ""
        html_part = ""
        for part in payload["parts"]:
            mime_type = part.get("mimeType", "")
            if mime_type == "text/plain":
                text_part = decode_part(part)
            elif mime_type == "text/html":
                html_part = decode_part(part)

        # Prefer plain text if available, otherwise use HTML
        return text_part or html_part
    return ""


def read_specific_mail(user_id, message_id, retry=False):
    credentials = fetch_third_party_credentials(user_id, "gsuite")
    access_token = credentials.get("access_token")
    refresh_token = credentials.get("refresh_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    response = requests.get(f"{BASE_URL}/messages/{message_id}", headers=headers)

    if response.status_code == 200:
        mail_data = response.json()
        important_info = {
            "sender": next(
                (
                    header["value"]
                    for header in mail_data["payload"]["headers"]
                    if header["name"].lower() == "from"
                ),
                None,
            ),
            "date": next(
                (
                    header["value"]
                    for header in mail_data["payload"]["headers"]
                    if header["name"].lower() == "date"
                ),
                None,
            ),
            "subject": next(
                (
                    header["value"]
                    for header in mail_data["payload"]["headers"]
                    if header["name"].lower() == "subject"
                ),
                None,
            ),
            "body": decode_body(mail_data["payload"]).strip(),
            "id": mail_data.get("id"),
            "threadId": mail_data.get("threadId"),
        }
        return important_info
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return read_specific_mail(user_id, message_id, retry=True)
    else:
        response.raise_for_status()


# print(read_specific_mail("jordan", "1927bfcc53385356"))


def create_message(to, subject, body):
    import base64
    from email.mime.text import MIMEText

    message = MIMEText(body)
    message["to"] = to
    message["subject"] = subject
    return base64.urlsafe_b64encode(message.as_bytes()).decode()


def send_mail(user_id, to, subject, body, retry=False):
    credentials = fetch_third_party_credentials(user_id, "gsuite")
    access_token = credentials.get("access_token")
    refresh_token = credentials.get("refresh_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    message = {"raw": create_message(to, subject, body)}

    response = requests.post(f"{BASE_URL}/messages/send", headers=headers, json=message)

    if response.status_code == 200:
        return response.json()
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return send_mail(user_id, to, subject, body, retry=True)
    else:
        response.raise_for_status()


# print(send_mail("jordan", "uditshiva08@gmail.com", "Test", "This is a test"))


def search_gmail(user_id, query, max_results=10, retry=False):
    credentials = fetch_third_party_credentials(user_id, "gsuite")
    access_token = credentials.get("access_token")
    refresh_token = credentials.get("refresh_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    params = {"q": query, "maxResults": max_results}

    response = requests.get(f"{BASE_URL}/messages", headers=headers, params=params)

    if response.status_code == 200:
        messages = response.json().get("messages", [])
        search_results = []
        for message in messages:
            message_data = read_specific_mail(user_id, message["id"])
            search_results.append(
                {
                    "id": message_data.get("id"),
                    "threadId": message_data.get("threadId"),
                    "subject": message_data.get("subject", None),
                    "from": message_data.get("sender", None),
                    "date": message_data.get("date", None),
                    "snippet": (
                        message_data.get("body", None)[:100]
                        if message_data.get("body")
                        else None
                    ),
                }
            )
        return {"query": query, "count": len(search_results), "results": search_results}
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return search_gmail(user_id, query, max_results, retry=True)
    else:
        response.raise_for_status()


# Example usage:
# search_results = search_gmail("jordan", "important meeting")
# print(search_results)
