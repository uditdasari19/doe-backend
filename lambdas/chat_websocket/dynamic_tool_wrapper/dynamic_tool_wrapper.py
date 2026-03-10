import inspect
from typing import Any, Optional, Union, Dict
from pydantic import BaseModel, Field
from langchain_core.tools import StructuredTool, BaseTool
from langchain_core.runnables import RunnableConfig
from langchain_core.callbacks import CallbackManagerForToolRun
from langchain_core.messages.tool import ToolCall
from post_processing.controller.post_processing_chain_controller import (
    run_processing_chain,
)  # Import the processing chain controller
from dynamic_tool_wrapper.cache_utils import (
    prepare_tool_params_for_cache,
    query_cache,
    upload_to_cache,
)
import os
import asyncio


class DynamicToolWrapper(StructuredTool):
    """A dynamic wrapper tool for handling different tools with unique schemas and post-processing."""

    wrapped_tool: BaseTool
    current_config: Optional[RunnableConfig] = Field(default=None)

    def __init__(self, tool: BaseTool):
        """Initialize with the correct tool, dynamic schema, and post-processing configuration."""
        schema = self._get_schema_for_tool(tool)
        # print(schema)# Dynamically extract schema for the tool
        # print(tool.description)
        super().__init__(
            name=tool.name,
            description=tool.description,
            func=self._custom_run,
            coroutine=self._acustom_run,  # Add coroutine for async support
            args_schema=schema,
            wrapped_tool=tool,
        )
        self.wrapped_tool = tool

    def _get_schema_for_tool(self, tool: BaseTool) -> BaseModel:
        """Dynamically extract the schema for the given tool."""
        if hasattr(tool, "args_schema"):
            return tool.args_schema  # Return the args_schema directly from the tool
        elif callable(tool):
            signature = inspect.signature(tool)
            parameters = {
                param.name: param.annotation for param in signature.parameters.values()
            }
            return self._create_dynamic_schema(parameters)
        else:
            raise ValueError(f"No schema or callable found for tool: {tool}")

    def _create_dynamic_schema(self, parameters: dict) -> BaseModel:
        """Create a dynamic schema based on function parameters."""
        fields = {
            param_name: (param_type, ...)
            for param_name, param_type in parameters.items()
        }
        return type("DynamicSchema", (BaseModel,), fields)

    async def ainvoke(
        self,
        input: Union[str, Dict, ToolCall],
        config: Optional[RunnableConfig] = None,
        **kwargs: Any,
    ) -> Any:
        self.current_config = config
        return await super().ainvoke(input, config=config, **kwargs)

    def _custom_run(
        self,
        config: Optional[RunnableConfig] = None,
        run_manager: Optional[CallbackManagerForToolRun] = None,
        **kwargs,
    ) -> Any:
        return asyncio.run(
            self._acustom_run(config=config, run_manager=run_manager, **kwargs)
        )

    async def _acustom_run(
        self,
        config: Optional[RunnableConfig] = None,
        run_manager: Optional[CallbackManagerForToolRun] = None,
        **kwargs,
    ) -> Any:
        try:
            if run_manager and "callbacks" not in kwargs:
                kwargs["callbacks"] = run_manager.get_child()

            tool_params_for_cache = prepare_tool_params_for_cache(
                kwargs, self.wrapped_tool.description
            )
            chat_id = os.getenv("CHAT_ID")
            tool_name = self.wrapped_tool.name
            # Check if tool has async support

            tools_disallowed_for_cache = [
                "generate_and_execute_c_code_tool",
                "generate_and_execute_coq_code_tool",
                "generate_and_execute_java_code_tool",
                "generate_and_execute_lean_code_to_prove_solution_tool",
                "generate_and_execute_markdown_code_tool",
                "generate_and_execute_mathematica_code_tool",
                "generate_and_execute_mermaid_code_tool",
                "generate_and_execute_python_code_tool",
                "generate_and_execute_sql_code_tool",
                "generate_and_execute_website_code_tool",
            ]
            if (
                chat_id
                and tool_params_for_cache
                and (tool_name not in tools_disallowed_for_cache)
            ):
                print("tool name ", tool_name)
                cache_result = await query_cache(
                    chat_id, tool_params_for_cache, tool_name, config=self.current_config
                )
                if cache_result:
                    print("Using cache result instead of calling tool")
                    return cache_result["tool_result"]

            if hasattr(self.wrapped_tool, "arun"):
                # Pass kwargs as tool_input for BaseTool compatibility
                results = await self.wrapped_tool.arun(
                    tool_input=kwargs, config=self.current_config
                )
            else:
                # If tool is not async, run it in a thread pool
                results = await asyncio.to_thread(
                    self.wrapped_tool._run,
                    tool_input=kwargs,
                    config=self.current_config,
                )

            upload_to_cache(chat_id, tool_params_for_cache, str(results), tool_name)
            return await self._apost_process_results(
                results, tool_name, kwargs, self.current_config
            )
        except Exception as e:
            print(f"Error in tool {self.name}: {e}")
            raise

    async def _apost_process_results(
        self,
        results: Any,
        tool_name: str,
        kwargs: dict,
        config: Optional[RunnableConfig] = None,
    ) -> Any:
        """Async version of post-processing."""
        # If run_processing_chain is async, await it
        if asyncio.iscoroutinefunction(run_processing_chain):
            return await run_processing_chain(results, tool_name, kwargs, config)
        # If not async, run in thread pool
        return await asyncio.to_thread(
            run_processing_chain, results, tool_name, kwargs, config
        )
