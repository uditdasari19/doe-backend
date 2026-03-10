import requests
from auth_utils import fetch_third_party_credentials
from tools.gsuite.utils.auth import refresh_access_token

BASE_URL = "https://sheets.googleapis.com/v4/spreadsheets"


def list_google_sheets(user_id, retry=False):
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
            "q": "mimeType='application/vnd.google-apps.spreadsheet'",
            "fields": "files(id,name,createdTime,modifiedTime)",
        },
    )

    if response.status_code == 200:
        sheets = response.json().get("files", [])
        for sheet in sheets:
            sheet["url"] = f"https://docs.google.com/spreadsheets/d/{sheet['id']}"
        return sheets
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return list_google_sheets(user_id, retry=True)
    else:
        response.raise_for_status()


def get_google_sheet_details(user_id, spreadsheet_id, retry=False):
    credentials = fetch_third_party_credentials(user_id, "gsuite")
    access_token = credentials.get("access_token")
    refresh_token = credentials.get("refresh_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    # Get spreadsheet metadata
    metadata_response = requests.get(f"{BASE_URL}/{spreadsheet_id}", headers=headers)

    # Get spreadsheet values (content)
    values_response = requests.get(
        f"{BASE_URL}/{spreadsheet_id}/values/A1:Z1000", headers=headers
    )

    if metadata_response.status_code == 200 and values_response.status_code == 200:
        metadata = metadata_response.json()
        values = values_response.json().get("values", [])
        return {
            "id": metadata.get("spreadsheetId"),
            "title": metadata.get("properties", {}).get("title"),
            "url": f"https://docs.google.com/spreadsheets/d/{metadata.get('spreadsheetId')}",
            "sheets": [
                {
                    "title": sheet.get("properties", {}).get("title"),
                    "sheetId": sheet.get("properties", {}).get("sheetId"),
                }
                for sheet in metadata.get("sheets", [])
            ],
            "values": values,
        }
    elif (
        metadata_response.status_code == 401 or values_response.status_code == 401
    ) and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return get_google_sheet_details(user_id, spreadsheet_id, retry=True)
    else:
        metadata_response.raise_for_status()
        values_response.raise_for_status()


def create_google_sheet(user_id, title, data, retry=False):
    credentials = fetch_third_party_credentials(user_id, "gsuite")
    access_token = credentials.get("access_token")
    refresh_token = credentials.get("refresh_token")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    # Create new spreadsheet
    create_body = {"properties": {"title": title}}

    create_response = requests.post(BASE_URL, headers=headers, json=create_body)

    if create_response.status_code == 200:
        spreadsheet_id = create_response.json()["spreadsheetId"]

        # Update values
        update_body = {"values": data}

        update_response = requests.put(
            f"{BASE_URL}/{spreadsheet_id}/values/A1:Z{len(data)}?valueInputOption=RAW",
            headers=headers,
            json=update_body,
        )

        if update_response.status_code == 200:
            return {
                "spreadsheetId": spreadsheet_id,
                "title": title,
                "url": f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}",
                "updatedCells": update_response.json().get("updatedCells"),
            }
        else:
            update_response.raise_for_status()
    elif create_response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return create_google_sheet(user_id, title, data, retry=True)
    else:
        create_response.raise_for_status()


def search_google_sheets(user_id, query, retry=False):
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
            "q": f"mimeType='application/vnd.google-apps.spreadsheet' and fullText contains '{query}'",
            "fields": "files(id,name,createdTime,modifiedTime)",
        },
    )

    if response.status_code == 200:
        sheets = response.json().get("files", [])
        for sheet in sheets:
            sheet["url"] = f"https://docs.google.com/spreadsheets/d/{sheet['id']}"
        return {"query": query, "count": len(sheets), "results": sheets}
    elif response.status_code == 401 and not retry:
        new_access_token = refresh_access_token(user_id, refresh_token)
        if new_access_token:
            return search_google_sheets(user_id, query, retry=True)
    else:
        response.raise_for_status()


# List all sheets
# print(list_google_sheets("jordan"))

# # Get details of a specific sheet
# details = get_google_sheet_details("jordan", "1CQHVgyMVHZ2ZWUKJlzzHclG0MB5txz46HdHAi8cWBqM")
# print(details)

# # Create a new sheet
# data = [["Name", "Age", "City"], ["John", "25", "New York"], ["Mary", "30", "Boston"]]
# new_sheet = create_google_sheet("jordan", "Simple Test Sheet", data)
# print(new_sheet)
# # Search sheets
# results = search_google_sheets("jordan", "superman")
# print(results)
