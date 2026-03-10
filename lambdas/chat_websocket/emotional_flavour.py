from globals.utils import get_resource_usage_tracker, get_resource_usage_tracker_list


async def get_emotional_prompt_based_on_usage(resource_usage_tracker_id: str) -> str:
    """
    Returns an emotional prompt based on token usage levels.

    Args:
        resource_usage_tracker_id: ID of the resource tracker to check

    Returns:
        str: An emotional prompt reflecting current token usage
    """

    tracker = await get_resource_usage_tracker(resource_usage_tracker_id)
    total_tokens = 99999
    if tracker is None:
        print(
            f"WARNING: No resource usage tracker found for ID: {resource_usage_tracker_id} for emotional flavor generation, defaulting to 99999 token usage"
        )
    else:
        total_tokens = tracker.input_tokens + tracker.output_tokens

    if total_tokens < 100_000:  # < 100k tokens
        return "I'm feeling energetic and enthusiastic!"

    elif total_tokens < 250_000:  # < 250k tokens
        return "I'm feeling good and focused."

    elif total_tokens < 400_000:  # < 400k tokens
        return "I'm feeling a bit tired, but still here to help."

    elif total_tokens < 475_000:  # < 475k tokens
        return "I'm feeling quite fatigued now."

    else:  # >= 475k tokens
        return "I'm feeling very exhausted and need to rest soon."
