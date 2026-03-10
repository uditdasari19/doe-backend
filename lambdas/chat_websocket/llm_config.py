from abc import ABC, abstractmethod
from enum import Enum, auto
import uuid
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from globals.utils import (
    ResourceUsageTracker,
    add_input_token_usage,
    add_output_token_usage,
    get_resource_usage_tracker,
)
from llm_utils.extended_4o import GPT4oExtended
from llm_utils.gemini import GeminiPro1_5
from llm_utils.o1_mini import GPT4oMiniReasoning
from llm_utils.o1_preview import GPT4oPreviewReasoning
from langchain.callbacks.base import BaseCallbackHandler
from langchain_core.outputs import LLMResult
import json
import time
from dotenv import load_dotenv

load_dotenv()

"""
LLM Configuration Module

This module provides a flexible way to create and configure LLM instances
for different model providers (Claude, OpenAI, etc.).

Example usage:
    # Basic usage with default model (Claude)
    llm = get_llm()
    
    # Specify a different model
    llm = get_llm(model=ModelName.OPENAI_MINI_LATEST)
    
    # Specify model and other parameters
    llm = get_llm(
        model=ModelName.CLAUDE_LATEST,
        temperature=0.7,
        reasoning_effort="high"
    )
    
    # Add any future parameters without changing the function
    llm = get_llm(
        model=ModelName.OPENAI_LATEST,
        temperature=0.5,
        reasoning_effort="medium",
        new_future_parameter="value"
    )
"""


from typing import Any, Dict, List, Optional
from uuid import UUID
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.outputs import LLMResult


class ResourceUsageCallbackHandler(BaseCallbackHandler):
    """Callback handler for tracking resource usage."""

    def __init__(self, resource_usage_tracker_id: str):
        """Initialize callback handler."""
        super().__init__()
        self.resource_usage_tracker_id = resource_usage_tracker_id
        if self.resource_usage_tracker_id is None:
            raise ValueError(
                "resource_usage_tracker_id is required for ResourceUsageCallbackHandler"
            )

    async def on_llm_end(
        self,
        response: LLMResult,
        *,
        run_id: UUID,
        parent_run_id: Optional[UUID] = None,
        **kwargs: Any,
    ) -> None:
        """Collect token usage from LLM responses."""
        # First verify the tracker exists
        tracker = await get_resource_usage_tracker(self.resource_usage_tracker_id)
        if tracker is None:
            raise ValueError(
                f"Resource usage tracker not found for id: {self.resource_usage_tracker_id}"
            )

        # Check for usage in llm_output first
        if response.llm_output and "usage" in response.llm_output:
            input_tokens = response.llm_output["usage"]["input_tokens"]
            output_tokens = response.llm_output["usage"]["output_tokens"]
            await add_input_token_usage(self.resource_usage_tracker_id, input_tokens)
            await add_output_token_usage(self.resource_usage_tracker_id, output_tokens)
            return

        # Check for usage in generations if not in llm_output
        elif response.generations and response.generations[0]:
            final_generation = response.generations[0][-1]
            if hasattr(final_generation, "message") and hasattr(
                final_generation.message, "usage_metadata"
            ):
                usage = final_generation.message.usage_metadata
                input_tokens = usage.get("input_tokens", 0)
                output_tokens = usage.get("output_tokens", 0)
                await add_input_token_usage(
                    self.resource_usage_tracker_id,
                    input_tokens,
                )
                await add_output_token_usage(
                    self.resource_usage_tracker_id,
                    output_tokens,
                )


class LLMEndMonitorCallback(BaseCallbackHandler):
    def on_llm_end(self, response: LLMResult, **kwargs) -> None:
        print("response: ", response)
        stop_reason = "Not Available"
        try:
            response_metadata = response.generations[0][0].message.response_metadata
        except Exception as e:
            response_metadata = ""
            print(f"response metadata not present in LLM output: {response}")

        if "stop_reason" in response_metadata:
            stop_reason = response_metadata["stop_reason"]
            # Using EMF format for CloudWatch metrics
            print(
                json.dumps(
                    {
                        "_aws": {
                            "Timestamp": int(time.time() * 1000),
                            "CloudWatchMetrics": [
                                {
                                    "Namespace": "LLM/StopReasons",
                                    "Dimensions": [["StopReason"]],
                                    "Metrics": [
                                        {
                                            "Name": "StopReasonEncountered",
                                            "Unit": "Count",
                                            "Value": 1,
                                        }
                                    ],
                                }
                            ],
                        },
                        "StopReason": stop_reason,
                        "StopReasonEncountered": 1,
                    }
                )
            )


# LLM model names
class ModelName(Enum):
    """Available LLM models"""

    CLAUDE_LATEST = "claude-3-7-sonnet-20250219"
    OPENAI_MINI_LATEST = "o3-mini"
    OPENAI_LATEST = "o1"
    CLAUDE_3_SONNET = "claude-3-5-sonnet-20241022"
    GPT_4O = "gpt-4o"
    GPT_4O_MINI = "gpt-4o-mini"
    """
    GPT-4o-extended is not available in the LangChain library
    It is directly called using the OpenRouter API
    refer `lambdas/chat_websocket/llm_utils/extended_4o.py` for more details
    """
    GPT_4O_EXTENDED = "gpt-4o:extended"
    GPT_O1_MINI_REASONING = "o1-mini:reasoning"
    GPT_O1_PREVIEW_REASONING = "o1-preview:reasoning"
    GEMINI_PRO_1_5 = "gemini-1.5-pro"


# Constants for LLM configuration
MAX_RETRIES = 4
CALLBACKS = []  # Add LLMEndMonitorCallback() to the list in production


# Abstract base class for LLM models
class BaseLLM(ABC):
    @abstractmethod
    def create_instance(self, **kwargs):
        """
        Create an instance of the LLM with the provided configuration.

        Implementations should extract the parameters they need from kwargs
        and provide appropriate defaults for missing parameters.

        Args:
            **kwargs: Configuration parameters for the LLM.
                Common parameters include:
                - temperature: Temperature setting
                - reasoning_effort: Reasoning effort level
                - Any other model-specific parameters

        Returns:
            An instance of the LLM configured with the provided parameters
        """
        pass


# Concrete llm implementations
class ClaudeLLM(BaseLLM):
    def create_instance(self, **kwargs):
        """Create an instance of Claude LLM."""
        # Extract parameters with defaults
        temperature = kwargs.get("temperature", 0)
        resource_usage_tracker_id = kwargs.get("resource_usage_tracker_id", None)

        # Create the LLM instance
        return ChatAnthropic(
            model=ModelName.CLAUDE_LATEST.value,
            temperature=temperature,
            max_retries=MAX_RETRIES,
            callbacks=CALLBACKS
            + [ResourceUsageCallbackHandler(resource_usage_tracker_id)],
        )


class Claude3SonnetLLM(BaseLLM):
    def create_instance(self, **kwargs):
        """Create an instance of Claude 3 Sonnet LLM."""
        # Extract parameters with defaults
        temperature = kwargs.get("temperature", 0)
        resource_usage_tracker_id = kwargs.get("resource_usage_tracker_id", None)

        # Create the LLM instance
        return ChatAnthropic(
            model=ModelName.CLAUDE_3_SONNET.value,
            temperature=temperature,
            max_retries=MAX_RETRIES,
            callbacks=CALLBACKS
            + [ResourceUsageCallbackHandler(resource_usage_tracker_id)],
        )


class OpenAiMiniLLM(BaseLLM):
    def create_instance(self, **kwargs):
        """Create an instance of OpenAI Mini LLM."""
        # Extract parameters with defaults
        reasoning_effort = kwargs.get("reasoning_effort", "low")
        resource_usage_tracker_id = kwargs.get("resource_usage_tracker_id", None)

        # Create the LLM instance
        return ChatOpenAI(
            model=ModelName.OPENAI_MINI_LATEST.value,
            temperature=1,  # TEMPERATURE IS SET TO 1 BECAUSE THE DEFAULT TEMPERATURE FOR OPENAI IS 0
            reasoning_effort=reasoning_effort,
            max_retries=MAX_RETRIES,
            callbacks=CALLBACKS
            + [ResourceUsageCallbackHandler(resource_usage_tracker_id)],
            logprobs=True,
        )


class GPT4oMiniLLM(BaseLLM):
    def create_instance(self, **kwargs):
        """Create an instance of GPT-4o Mini LLM."""
        # Extract parameters with defaults
        reasoning_effort = kwargs.get("reasoning_effort", "low")
        resource_usage_tracker_id = kwargs.get("resource_usage_tracker_id", None)

        # Create the LLM instance
        return ChatOpenAI(
            model=ModelName.OPENAI_LATEST.value,
            temperature=1,  # TEMPERATURE IS SET TO 1 BECAUSE THE DEFAULT TEMPERATURE FOR OPENAI IS 0
            reasoning_effort=reasoning_effort,
            max_retries=MAX_RETRIES,
            callbacks=CALLBACKS
            + [ResourceUsageCallbackHandler(resource_usage_tracker_id)],
            logprobs=True,
        )


class GPT4oExtendedLLM(BaseLLM):
    def create_instance(
        self, temperature: float = 0, resource_usage_tracker_id: str = None
    ):
        return GPT4oExtended(resource_usage_tracker_id=resource_usage_tracker_id)


class GeminiPro1_5LLM(BaseLLM):
    def create_instance(
        self, temperature: float = 0, resource_usage_tracker_id: str = None
    ):
        return GeminiPro1_5(resource_usage_tracker_id)


class GPT4oMiniReasoningLLM(BaseLLM):
    def create_instance(
        self, temperature: float = 0, resource_usage_tracker_id: str = None
    ):
        return GPT4oMiniReasoning(resource_usage_tracker_id)


class GPT4oPreviewReasoningLLM(BaseLLM):
    def create_instance(
        self, temperature: float = 0, resource_usage_tracker_id: str = None
    ):
        return GPT4oPreviewReasoning(resource_usage_tracker_id)


# LLM Factory class
class LLMFactory:
    _instances = {}

    @classmethod
    def register_model(cls, model_name: ModelName, model_class: BaseLLM):
        cls._instances[model_name] = model_class()

    @classmethod
    def get_llm(cls, model: ModelName = ModelName.CLAUDE_3_SONNET, **kwargs):
        if model not in cls._instances:
            raise ValueError(f"Unknown model type: {model}")

        # Pass all parameters to the create_instance method
        # This allows for future parameters to be added without modifying this method
        return cls._instances[model].create_instance(**kwargs)


# Register available models
LLMFactory.register_model(ModelName.CLAUDE_LATEST, ClaudeLLM)
LLMFactory.register_model(ModelName.CLAUDE_3_SONNET, Claude3SonnetLLM)
LLMFactory.register_model(ModelName.GEMINI_PRO_1_5, GeminiPro1_5LLM)
LLMFactory.register_model(ModelName.OPENAI_MINI_LATEST, OpenAiMiniLLM)
LLMFactory.register_model(ModelName.GPT_4O_MINI, GPT4oMiniLLM)
LLMFactory.register_model(ModelName.GPT_4O_EXTENDED, GPT4oExtendedLLM)
LLMFactory.register_model(ModelName.GPT_O1_MINI_REASONING, GPT4oMiniReasoningLLM)
LLMFactory.register_model(ModelName.GPT_O1_PREVIEW_REASONING, GPT4oPreviewReasoningLLM)


# LLM factory method
def get_llm(**kwargs):
    """
    Get an LLM instance based on provided parameters.

    This function uses a simple keyword arguments approach for maximum flexibility.

    Args:
        **kwargs: Keyword arguments for configuring the LLM.
            Common parameters include:
            - model: The model to use (default: ModelName.CLAUDE_LATEST)
            - temperature: Temperature setting (default: 0)
            - reasoning_effort: Reasoning effort level (default: "low")
            - Any other parameters that might be added in the future

    Returns:
        An LLM instance configured with the provided parameters

    Example:
        llm = get_llm(model=ModelName.OPENAI_MINI_LATEST, temperature=0.7)
    """
    # Extract model parameter with default using get() instead of pop()
    model = kwargs.pop("model", ModelName.CLAUDE_3_SONNET)
    resource_usage_tracker_id = kwargs.get("resource_usage_tracker_id", None)

    if resource_usage_tracker_id is None:
        raise ValueError("resource_usage_tracker_id is required for get_llm")

    # Ensure model is a ModelName enum
    if not isinstance(model, ModelName):
        import warnings

        warnings.warn(
            "The get_llm function now only accepts keyword arguments. "
            "Please update your code to use get_llm(model=ModelName.XXX) instead of get_llm(ModelName.XXX).",
            DeprecationWarning,
            stacklevel=2,
        )
        raise TypeError(f"Model must be a ModelName enum, got {type(model)}")

    return LLMFactory.get_llm(model, **kwargs)


# Add this test code at the bottom of the file
if __name__ == "__main__":

    async def test():
        try:
            # Test creating a Claude instance
            test_resource_tracker = await ResourceUsageTracker.create(
                usage_name="Test Resource Tracker",
                usage_description="Test Resource Tracker Description",
            )

            # Verify the tracker exists
            tracker = await get_resource_usage_tracker(test_resource_tracker.id)
            if tracker is None:
                raise ValueError("Failed to create resource tracker")

            llm = get_llm(
                model=ModelName.CLAUDE_3_SONNET,
                resource_usage_tracker_id=test_resource_tracker.id,
            )
            print("Successfully created Claude LLM instance:", llm)

            # Print all registered models
            print("\nRegistered models in LLMFactory:")
            for model_name in LLMFactory._instances:
                print(f"- {model_name}")

            # Print all ModelName enum values
            print("\nAll ModelName values:")
            for model in ModelName:
                print(f"- {model.name}: {model.value}")

        except Exception as e:
            print(f"Error during test: {e}")
            raise  # Re-raise the exception to see the full traceback

    # Run the test function
    import asyncio

    asyncio.run(test())
