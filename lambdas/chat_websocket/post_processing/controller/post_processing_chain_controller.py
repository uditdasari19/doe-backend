from typing import Any, Optional
from langchain_core.runnables.config import RunnableConfig
from post_processing.post_processing_functions.add_context.add_context import (
    add_context,
)
from post_processing.post_processing_functions.enrich_with_multi_modal_context.enrich_with_multi_modal_context import (
    enrich_with_multi_modal_context,
)
from post_processing.post_processing_functions.extract_relevant_context.extract_relevant_context import (
    extract_relevant_context,
)
from post_processing.post_processing_functions.add_context.config import (
    CONFIG as ADD_CONTEXT_CONFIG,
)
from post_processing.post_processing_functions.enrich_with_multi_modal_context.config import (
    CONFIG as ENRICH_WITH_MULTIMODAL_CONFIG,
)
from post_processing.post_processing_functions.extract_relevant_context.config import (
    CONFIG as EXTRACT_RELEVANT_CONTEXT_CONFIG,
)
from post_processing.post_processing_functions.store_info_to_vdb_and_return_one_line_summary.config import (
    CONFIG as STORE_INFO_TO_VDB_AND_RETURN_ONE_LINE_SUMMARY_CONFIG,
)

from post_processing.post_processing_functions.store_info_to_vdb_and_return_one_line_summary.store_info_to_vdb_and_return_one_line_summary import (
    store_info_to_vdb_and_return_one_line_summary,
)
from post_processing.util.utils import validate_config


POST_PROCESSING_FUNCTIONS = [
    {"function": add_context, "config": ADD_CONTEXT_CONFIG},
    {"function": extract_relevant_context, "config": EXTRACT_RELEVANT_CONTEXT_CONFIG},
    {
        "function": enrich_with_multi_modal_context,
        "config": ENRICH_WITH_MULTIMODAL_CONFIG,
    },
    {
        "function": store_info_to_vdb_and_return_one_line_summary,
        "config": STORE_INFO_TO_VDB_AND_RETURN_ONE_LINE_SUMMARY_CONFIG,
    },
    # Add more functions here as needed
]


async def run_processing_chain(
    results: Any,
    tool_name: str,
    kwargs: dict,
    runnable_config: Optional[RunnableConfig] = None,
) -> Any:
    """
    Run the post-processing functions based on the provided tool and configuration.
    """

    # Validate all configurations before processing
    for item in POST_PROCESSING_FUNCTIONS:
        validate_config(item["config"])

    # Iterate over all post-processing functions and apply them if needed
    for item in POST_PROCESSING_FUNCTIONS:
        function = item["function"]
        config = item["config"]

        if "include" in config:
            # Apply the function only if the tool is in the 'include' list
            if tool_name in config["include"]:
                results = await function(tool_name, results, kwargs, runnable_config)

        elif "exclude" in config:
            # Apply the function only if the tool is NOT in the 'exclude' list
            if tool_name not in config["exclude"]:
                results = await function(tool_name, results, kwargs, runnable_config)

    return results
