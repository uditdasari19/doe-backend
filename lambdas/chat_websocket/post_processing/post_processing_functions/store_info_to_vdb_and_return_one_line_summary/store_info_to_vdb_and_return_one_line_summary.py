from typing import Optional, Any
import uuid
from langchain_core.runnables.config import RunnableConfig
from tools.agent_loop_memory.ingest_agent_loop_memory import ingest_agent_loop_memory
from tools.tool_response_post_processing.summary_with_exploration_options.summary_with_exploration_options import (
    generate_summary_with_exploration_options,
)


async def store_info_to_vdb_and_return_one_line_summary(
    tool_name: str,
    information: Any,
    kwargs: dict,
    config: Optional[RunnableConfig] = None,
) -> Optional[str]:
    configurable = config.get("configurable", {})
    agent_loop_id = configurable.get("agent_loop_id", None)
    resource_usage_tracker_id = configurable.get("resource_usage_tracker_id", None)
    source_url = kwargs.get("url", None)
    content_focus = kwargs.get("content_focus", "Everything listed is important.")
    if agent_loop_id:
        # Create directory in /tmp for agent loop
        import os

        agent_dir = f"tmp/{agent_loop_id}"
        if not os.path.exists(agent_dir):
            os.makedirs(agent_dir)

        # Store information in file
        file_path = f"{agent_dir}/{uuid.uuid4()}.txt"
        with open(file_path, "w") as f:
            f.write(str(information))

        ingest_agent_loop_memory(str(information), agent_loop_id, source_url)
        return await generate_summary_with_exploration_options(
            content_focus,
            information,
            resource_usage_tracker_id=resource_usage_tracker_id,
        )
    else:
        return information
