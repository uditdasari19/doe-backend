from tools.archival_memory.ingest_archival_memory import ingest_archival_memory
from tools.archival_memory.retrieve_archival_memory import retrieve_archival_memory

from dynamic_tool_wrapper.dynamic_tool_wrapper import (
    DynamicToolWrapper,
)

TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in  [
        ingest_archival_memory,
        retrieve_archival_memory,
    ]
]
