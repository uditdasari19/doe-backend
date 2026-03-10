from tools.gsuite.tools.gmail.read_user_mail_from_gmail import read_user_mail_from_gmail
from tools.gsuite.tools.gmail.search_gmail import search_gmail_tool

# from tools.gsuite.tools.gmail.send_mail_using_gmail import send_mail_using_gmail
# from tools.gsuite.tools.gsuite_calendar.add_calendar_event import (
#   add_calendar_event_tool,
# )
from tools.gsuite.tools.gsuite_calendar.get_calendar_events import (
    get_calendar_events_tool,
)

# from tools.gsuite.tools.gsuite_docs.create_new_google_doc import (
#   create_new_google_doc_tool,
# )
from tools.gsuite.tools.gsuite_docs.fetch_google_doc_info import (
    fetch_google_doc_info_tool,
)
from tools.gsuite.tools.gsuite_docs.search_google_docs import search_google_docs_tool

from tools.gsuite.tools.google_sheets.list_user_google_sheets import (
    list_user_google_sheets,
)
from tools.gsuite.tools.google_sheets.get_google_sheet_details import (
    get_user_google_sheet_details,
)

# from tools.gsuite.tools.google_sheets.create_google_sheet import (
#   create_user_google_sheet,
# )
from tools.gsuite.tools.google_sheets.search_google_sheets import (
    search_user_google_sheets,
)
from tools.gsuite.tools.google_slides.list_google_slides import (
    list_user_google_slides,
)
from tools.gsuite.tools.google_slides.get_google_slide_details import (
    get_user_google_slide_details,
)

# from tools.gsuite.tools.google_slides.create_google_slide import (
#   create_user_google_slide,
# )
from tools.gsuite.tools.google_slides.search_google_slides import (
    search_user_google_slides,
)
from dynamic_tool_wrapper.dynamic_tool_wrapper import DynamicToolWrapper

TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in [
        read_user_mail_from_gmail,
        search_gmail_tool,
        #   send_mail_using_gmail,
        get_calendar_events_tool,
        #   add_calendar_event_tool,
        #   create_new_google_doc_tool,
        fetch_google_doc_info_tool,
        search_google_docs_tool,
        list_user_google_sheets,
        get_user_google_sheet_details,
        #   create_user_google_sheet,
        search_user_google_sheets,
        list_user_google_slides,
        get_user_google_slide_details,
        #   create_user_google_slide,
        search_user_google_slides,
    ]
]
