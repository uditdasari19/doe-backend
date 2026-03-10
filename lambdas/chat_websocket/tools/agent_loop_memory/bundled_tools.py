from tools.agent_loop_memory.ingest_agent_loop_memory import ingest_agent_loop_memory
from tools.agent_loop_memory.retrieve_agent_loop_memory import (
    retrieve_agent_loop_memory,
)

from dynamic_tool_wrapper.dynamic_tool_wrapper import (
    DynamicToolWrapper,
)

TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in [
        ingest_agent_loop_memory,
        retrieve_agent_loop_memory,
    ]
]
