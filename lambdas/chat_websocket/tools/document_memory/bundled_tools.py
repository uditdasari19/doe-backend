from tools.document_memory.retrieve_document_memory import retrieve_document_memory
from dynamic_tool_wrapper.dynamic_tool_wrapper import (
    DynamicToolWrapper,
)


TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in  [
        retrieve_document_memory,
    ]
]