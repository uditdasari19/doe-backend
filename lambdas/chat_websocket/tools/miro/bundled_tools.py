from tools.miro.tools.fetch_miro_board_info import fetch_miro_board_info
from tools.miro.tools.fetch_all_miro_user_boards import fetch_all_miro_user_boards
from dynamic_tool_wrapper.dynamic_tool_wrapper import DynamicToolWrapper

TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in [
        fetch_miro_board_info,
        fetch_all_miro_user_boards,
    ]
]
