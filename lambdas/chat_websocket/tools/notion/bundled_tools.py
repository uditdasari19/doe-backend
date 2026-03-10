# from tools.notion.tools.add_content_to_notion_page import add_content_to_notion_page
# from tools.notion.tools.create_new_notion_page import create_new_notion_page
from tools.notion.tools.fetch_notion_page_content import fetch_notion_page_content
from tools.notion.tools.fetch_all_user_notion_pages import fetch_all_user_notion_pages
from tools.notion.tools.search_notion_for_user_pages import search_notion_for_user_pages
from dynamic_tool_wrapper.dynamic_tool_wrapper import DynamicToolWrapper

TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in [
        #   add_content_to_notion_page,
        #   create_new_notion_page,
        fetch_notion_page_content,
        fetch_all_user_notion_pages,
        search_notion_for_user_pages,
    ]
]
