from llm_config import get_llm, ModelName
from data_classes.task_type import TaskType
from data_classes.detail_intent import DetailIntent
from typing import List, Dict, Tuple
from datetime import datetime
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from llm_utils.gemini import GeminiPro1_5, query_gemini_pro_1_5


class Event(BaseModel):
    event_type: str = Field(description="Type of event")
    event_details: str = Field(
        description="Some details regarding event that might be helpful while constructing a personalized message for user"
    )
    event_timestamp: str = Field(description="Timestamp of the event in ISO format")


class PeriodicEvent(BaseModel):
    is_event_periodic: bool = Field(description="is event periodic in nature")
    renewed_event: Event = Field(description="Future event information")


class Events(BaseModel):
    events: List[Event] = Field(description="events extracted from message")


async def extract_events_from_user_message(
    user_message: str, resource_usage_tracker_id: str
):
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)

    prompt = f"""
        Extract specific, upcoming user events from the message that could be used for personalized messaging. 

        Here is the message: {user_message}
        Here is the current time: {datetime.now().isoformat()}

        Extraction Guidelines:
        - Identify clear, concrete events like birthdays, anniversaries, exams, parties, graduations, trips, or significant personal milestones
        - Consider both near-future and specific calendar events
        - In case the time is not specified in the message just assume it to be 00:00:00
        - Only extract events with high confidence
        - Return events as a structured list with event type and relevant date/details
        - If no clear events are found, return an empty list

        Event Attributes to Capture:
        - Event Type (e.g., birthday, exam, party)
        - Approximate or Exact Date
        - Optional Context or Additional Details      
        """

    output = await llm.with_structured_output(Events).ainvoke(prompt)

    return output.events


async def event_renewal(event: Event, resource_usage_tracker_id: str):
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)

    prompt = f"""
        Here is a event information about the user: {event}

        Based on event information please tell if the event is periodic or not. In case 
        event is periodic in nature, update the event_timestamp to the next time when event would happen.

        Example of periodic events: birthday, anniversary etc.
        """

    output = await llm.with_structured_output(PeriodicEvent).ainvoke(prompt)

    return output


async def augment_chatbot_reply_with_events(
    chatbot_reply, events, resource_usage_tracker_id: str
):
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)
    prompt = f"""
            We have a chatbot named Doe, which has generated the following reply to a user's query: {chatbot_reply}

            Using the following past events from the user's history: {events}, enhance the reply to make it feel personalized and relevant.

            Note: the events are in past so structure the message accordingly.
            """

    response = await GeminiPro1_5(
        resource_usage_tracker_id=resource_usage_tracker_id
    ).ainvoke(prompt)

    return response.content


async def change_text_for_audio(
    agent_response: str,
    user_message: str,
    user_emotions: List[Tuple[str, float]],
    resource_usage_tracker_id: str,
) -> str:
    """
    Convert the agent's response text into a speech-synthesis-friendly format,
    incorporating user emotions and directly generating SSML for expressive speech synthesis.

    Parameters:
    - agent_response: The AI-generated response to be converted for speech.
    - user_message: The original user input that prompted the response.
    - user_emotions: A list of tuples (emotion_name, emotion_score), sorted in descending order.

    Returns:
    - A string containing SSML-formatted text optimized for expressive speech synthesis.
    """

    emotions_bullet_list = "\n".join(
        [f"- {emotion}: {score:.2f}" for emotion, score in user_emotions]
    )
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)

    prompt = f"""
    You are an expert AI assistant transforming text for expressive speech synthesis.

    **CONTEXT:**
    - The user’s message: "{user_message}"
    - Detected strongest user emotions (with scores):
      {emotions_bullet_list}

    **TASK:**
    1. Modify the following AI response for **natural, expressive speech**, reflecting the detected emotional tones.
    2. Convert the enhanced speech text into **valid SSML format** for text-to-speech synthesis.

    **Original Response:**  
    "{agent_response}"

    **GUIDELINES:**  
    - **Emotion Adaptation:**  
      - If **anger/frustration** is detected (score > 0.5), add urgency or sharpness.  
      - If **sadness/concern** is detected, soften the tone for empathy.  
      - If **excitement/joy** is high, make the speech more enthusiastic.  
      - If multiple emotions exist, balance the tone naturally.  

    - **Speech Enhancements:**  
      - Add **short emotional stage directions** when necessary, e.g.,  
        - (gently) "I understand how you feel..."  
        - (excitedly) "That’s amazing!"  
        - (frustrated) "This isn't fair at all!"  
      - Use **pauses** (`<break time='x.xs' />`) for natural pacing. Example:  
        - "Hold on... <break time='1.5s' /> Alright, I have an idea."  
      - Adjust phrasing for **expressiveness**, using ellipses, repetitions, or adjusted spellings.  
        - Example: "I... I didn’t expect that!"  

    - **SSML Formatting:**  
      - Use `<prosody>` for pitch, rate, and volume changes.  
      - Use `<break>` for appropriate pauses.  
      - Use `<emphasis>` to highlight key phrases.  
      - Ensure the **output is valid SSML** and ready for direct speech synthesis.  

    **Final Output:**  
    Provide a **single SSML block** that retains the original message, enhances speech expressiveness, and is correctly formatted.
    """

    class SSMLResponse(BaseModel):
        ssml_text: str = Field(description="SSML-formatted speech text")

    ssml_response = (
        await llm.with_structured_output(SSMLResponse).ainvoke(prompt).ssml_text
    )

    # -start--------------------------SSML Response-----------------------------------#
    print(ssml_response)
    # -start--------------------------SSML Response-----------------------------------#

    return ssml_response
