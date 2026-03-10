from .plan import Plan
from typing import List, Optional, Tuple, Annotated, TypedDict
import operator


class PlanExecute(TypedDict):
    """State of the plan and execute model."""

    user_id: str
    chat_id: str
    perform_comprehensive_web_search: bool
    session_id: str
    current_date_time_iso: str
    input: str
    plan: Plan
    past_steps: Annotated[List[Tuple], operator.add]
    existing_messages: str
    response: str
    url_to_stream_spotify_audio_on_user_device: List[str]
    reflection_iterations_pending: int
    regenerate_response_instructions: str
    latitude: str
    longitude: str
