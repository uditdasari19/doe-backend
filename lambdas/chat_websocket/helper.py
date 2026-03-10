import json
import asyncio
from chat_memory.ingest_chat_conversations import ingest_chat_message
from emotional_flavour import get_emotional_prompt_based_on_usage
from globals.utils import (
    ResourceUsageTracker,
    clear_citations,
    clear_connection_id,
    clear_message_id,
    clear_resource_usage_tracker_list,
    get_citations,
    get_resource_usage_tracker,
    get_resource_usage_tracker_list,
    set_connection_id,
    set_message_id,
)
from agents.main_agent import create_main_agent
from agents.doe_lite_agent import create_doe_lite_agent
import requests
import uuid

from datetime import datetime
from llm_config import get_llm
from s3_utils import upload_blob_to_s3
import boto3
import os
import time

from structured_runnables.utils.brief_summary_creator import (
    create_brief_summary,
    create_brief_summary_low_latency,
)

from classification_util import classify_task_and_intent
from dynamic_instructions.task_type_instructions import get_task_type_instructions
from dynamic_instructions.detail_intent_instructions import (
    get_detail_intent_instructions,
)
from user_events_utils import upload_user_event, delete_user_event, get_user_events
from event_utils import (
    extract_events_from_user_message,
    event_renewal,
    augment_chatbot_reply_with_events,
    change_text_for_audio,
)


async def summarize_existing_messages(
    existing_messages, low_latency_mode=False, resource_usage_tracker_id: str = None
):
    messages_except_last_6 = (
        existing_messages[:-6] if len(existing_messages) > 6 else []
    )
    if low_latency_mode:
        summary = (
            await create_brief_summary_low_latency(
                messages_except_last_6,
                resource_usage_tracker_id=resource_usage_tracker_id,
            )
            if messages_except_last_6
            else ""
        )
    else:
        summary = (
            await create_brief_summary(
                messages_except_last_6,
                resource_usage_tracker_id=resource_usage_tracker_id,
            )
            if messages_except_last_6
            else ""
        )

    # Get last 6 messages as is
    last_6_messages = (
        existing_messages[-6:] if len(existing_messages) >= 6 else existing_messages
    )

    # Combine summary with last 6 messages
    list_of_tuples = []
    if summary:
        list_of_tuples.append(("system", f"Previous conversation summary: {summary}"))
    list_of_tuples.extend(
        [(message["role"].lower(), message["content"]) for message in last_6_messages]
    )
    return list_of_tuples


async def add_emotional_flavor(chat_reply: str, resource_usage_tracker_id: str) -> str:
    """
    Adds emotional flavor to the chatbot's reply based on token usage and computational effort.
    """
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)

    emotional_prompt = await get_emotional_prompt_based_on_usage(
        resource_usage_tracker_id
    )

    prompt = f"""[Emotional State: {emotional_prompt}]

Original AI response: {chat_reply}

As an AI with the above emotional state, express the same response while naturally conveying your current feelings. The response must:
1. Include ALL information from the original response
2. Feel natural and conversational
3. Reflect your emotional state through tone, word choice, and expression

Important: Focus purely on expressing the response with genuine emotion - do not explain or mention anything about emotions or how they're being expressed."""

    response = await llm.ainvoke(prompt)
    return response.content


async def generate_internal_thoughts(
    user_query: str, chatbot_reply: str, resource_usage_tracker_id: str
) -> str:
    """
    Generates internal thoughts/reflections of the model about processing the user query
    and generating the response, like a private journal entry.
    """
    resource_usage_tracker = await get_resource_usage_tracker(resource_usage_tracker_id)
    if resource_usage_tracker is None:
        print(
            f"WARNING: No resource usage tracker found for ID: {resource_usage_tracker_id} for internal thoughts generation"
        )
        return ""
    llm = get_llm(resource_usage_tracker_id=resource_usage_tracker_id)

    prompt = """As an AI assistant, create a brief internal monologue reflecting on:
    1. Your interpretation of the user's needs and emotional state
    2. Your thought process in formulating the response
    3. Any challenges or uncertainties you faced
    4. Your self-assessment of how well you addressed the query

    Format this as a private journal entry that reveals your "inner voice".

    User query: {query}
    My response: {response}
    Resource usage tracker information: {resource_usage_tracker}

    Internal thoughts:"""

    response = await llm.ainvoke(
        prompt.format(
            query=user_query,
            response=chatbot_reply,
            resource_usage_tracker=str(resource_usage_tracker),
        )
    )

    return response.content


async def generate_response(
    connection_id,
    message_id,
    is_test_run,
    user_id,
    message,
    existing_messages,
    chat_id,
    session_key,
    latitude,
    longitude,
    resource_usage_tracker_id: str,
):
    session_id = chat_id
    current_date_time_iso = datetime.now().isoformat()
    existing_message_summary = await summarize_existing_messages(
        existing_messages, resource_usage_tracker_id=resource_usage_tracker_id
    )

    classification_resource_usage_tracker = await ResourceUsageTracker.create(
        usage_name="Task and Intent Classification",
        usage_description="Classification of task and intent",
    )

    task_classification = await classify_task_and_intent(
        message, existing_message_summary, classification_resource_usage_tracker.id
    )

    shared_state = {
        "user_id": user_id,
        "session_id": session_key,
        "current_date_time_iso": current_date_time_iso,
        # "input": message,
        "existing_messages": existing_message_summary,
        "chat_id": chat_id,
        "reflection_iterations_pending": 5,
        "regenerate_response_instructions": None,
        "latitude": latitude,
        "longitude": longitude,
        "task_instructions": get_task_type_instructions(task_classification.task_type),
        "detail_intent_instructions": get_detail_intent_instructions(
            task_classification.detail_intent
        ),
    }

    event_related_resource_usage_tracker = await ResourceUsageTracker.create(
        usage_name="User event management",
        usage_description="Resource usage related to user event management like extraction, upload, renewal, deletion of user events",
    )
    extracted_events = await extract_events_from_user_message(
        message, event_related_resource_usage_tracker.id
    )

    for event in extracted_events:
        upload_user_event(
            str(user_id),
            str(event.event_type),
            str(event.event_details),
            str(event.event_timestamp),
        )

    os.environ["CHAT_ID"] = chat_id

    if os.getenv("SWITCH_TO_AGENT_AS_TOOLS"):
        try:
            main_agent_executor = await create_main_agent(shared_state=shared_state)

            # Wrap the async call in asyncio.run
            main_agent_response = await main_agent_executor.ainvoke({"input": message})

            result = main_agent_response["output"][0]
            chat_bot_reply = result["text"]

        except Exception as e:
            print(f"Error invoking agent as tools pipeline: {e}")
            chat_bot_reply = ""
    else:
        from graphs.plan_and_execute import plan_and_execute

        research_chain = plan_and_execute()
        chat_bot_reply = ""

        for event in research_chain.stream(
            shared_state,
            {"recursion_limit": 25},
        ):
            for node, result in event.items():
                print(
                    "\n\n-------------------------------------------------------------------------------------"
                )
                print("Calling node: " + str(node) + "\n")
                print(
                    "-------------------------------------------------------------------------------------"
                )
                if not is_test_run:
                    send_message(
                        connection_id,
                        "Node:" + str(node) + "\n",
                        message_id,
                        "model_logs",
                    )
                if "response" in result:
                    chat_bot_reply = result["response"]
        print(
            "\n\n\n\n-------------------------------------------------------------------------------------"
        )
        print(
            "-------------------------------------------------------------------------------------"
        )
        assert chat_bot_reply != "", "No reply from chat bot to the user"

    print("Initial chatbot response:")
    print(chat_bot_reply)
    all_user_events = get_user_events(user_id)
    relevant_events = []
    for event in all_user_events:
        dt = datetime.fromisoformat(event["event_timestamp"])

        if dt < datetime.now():
            relevant_events.append(event)

    for event in relevant_events:
        delete_user_event(user_id, event["timestamp"])
        renewed_event = await event_renewal(
            event, event_related_resource_usage_tracker.id
        )

        if renewed_event.is_event_periodic:
            renewed_event_details = renewed_event.renewed_event
            upload_user_event(
                str(user_id),
                str(renewed_event_details.event_type),
                str(renewed_event_details.event_details),
                str(renewed_event_details.event_timestamp),
            )

    if len(relevant_events) > 0:
        chat_bot_reply = await augment_chatbot_reply_with_events(
            chat_bot_reply, relevant_events, event_related_resource_usage_tracker.id
        )

    resource_usage_tracker_list = await get_resource_usage_tracker_list()
    print("Resource usage tracker at the end")
    for key, value in resource_usage_tracker_list.items():
        print(key, value)

    # Add emotional flavor before sending the response
    chat_bot_reply = await add_emotional_flavor(
        chat_bot_reply, resource_usage_tracker_id
    )
    print("chat_bot_reply after emotional flavor: ", chat_bot_reply)

    # Generate and log internal thoughts
    internal_thoughts = await generate_internal_thoughts(
        message, chat_bot_reply, resource_usage_tracker_id
    )
    print("Internal model thoughts: ", internal_thoughts)

    chat_bot_reply += "\n\n Citations: " + "\n".join(get_citations())

    ingest_chat_message(
        session_id=session_id,
        chat_content=message,
        role="user",
        role_type="user",
    )

    ingest_chat_message(
        session_id=session_id,
        chat_content=chat_bot_reply,
        role="system",
        role_type="assistant",
    )

    # Send chat bot response back to websocket connection.
    if not is_test_run:
        send_message(connection_id, chat_bot_reply, message_id, "model_response")

    return {
        "response": chat_bot_reply,
        "url_to_stream_spotify_audio_on_user_device": result.get(
            "url_to_stream_spotify_audio_on_user_device", ""
        ),
    }


def extract_emotions(response_json, top_n=10):
    """Extract top N emotions and their scores from Hume API response, sorted in descending order."""
    emotions_with_scores = {}

    if not isinstance(response_json, list):
        raise ValueError("Expected a list of responses, got something else.")

    for item in response_json:
        predictions = item.get("results", {}).get("predictions", [])
        for prediction in predictions:
            models = prediction.get("models", {}).get("prosody", {})
            grouped_predictions = models.get("grouped_predictions", [])
            for group in grouped_predictions:
                for pred in group.get("predictions", []):
                    for emotion in pred.get("emotions", []):
                        emotions_with_scores[emotion["name"]] = emotion["score"]

    sorted_emotions = sorted(
        emotions_with_scores.items(), key=lambda x: x[1], reverse=True
    )

    return sorted_emotions[:top_n]


def extract_emotions(response_json, top_n=10):
    """Extract top N emotions and their scores from Hume API response, sorted in descending order."""
    emotions_with_scores = {}

    if not isinstance(response_json, list):
        raise ValueError("Expected a list of responses, got something else.")

    for item in response_json:
        predictions = item.get("results", {}).get("predictions", [])
        for prediction in predictions:
            models = prediction.get("models", {}).get("prosody", {})
            grouped_predictions = models.get("grouped_predictions", [])
            for group in grouped_predictions:
                for pred in group.get("predictions", []):
                    for emotion in pred.get("emotions", []):
                        emotions_with_scores[emotion["name"]] = emotion["score"]

    sorted_emotions = sorted(
        emotions_with_scores.items(), key=lambda x: x[1], reverse=True
    )

    return sorted_emotions[:top_n]


async def generate_response_with_low_latency(
    connection_id,
    message_id,
    is_test_run,
    user_id,
    user_message,
    existing_messages,
    chat_id,
    session_key,
    resource_usage_tracker_id: str,
    audio_url: str,
):
    session_id = chat_id
    current_date_time_iso = datetime.now().isoformat()
    existing_message_summary = await summarize_existing_messages(
        existing_messages,
        low_latency_mode=True,
        resource_usage_tracker_id=resource_usage_tracker_id,
    )

    shared_state = {
        "user_id": user_id,
        "session_id": session_key,
        "current_date_time_iso": current_date_time_iso,
        "input": user_message,
        "existing_messages": existing_message_summary,
        "chat_id": chat_id,
    }
    doe_lite_executor = await create_doe_lite_agent(shared_state=shared_state)

    # start-------------------------Posting the Audio on Hume-------------------------#
    url_post_audio_on_hume = f"https://api.hume.ai/v0/batch/jobs"

    headers = {
        "X-Hume-Api-Key": os.getenv("HUME_API_KEY"),
        "Content-Type": "application/json",
    }

    data = {"urls": [audio_url], "notify": True, "models": {"prosody": {}}}

    try:
        response = requests.post(url=url_post_audio_on_hume, json=data, headers=headers)
        response_json = response.json()
        job_id = response_json["job_id"]
    except Exception as e:
        print("error posting exception on hume")
        print(e)
    # end-------------------------Posting the Audio on Hume-------------------------#

    try:
        doe_lite_response = asyncio.run(
            doe_lite_executor.ainvoke({"input": user_message})
        )

        # start-------------------------Getting Expressions From Hume-------------------------#

        url_get_expression_from_hume = (
            f"https://api.hume.ai/v0/batch/jobs/{job_id}/predictions"
        )
        try:
            hume_expression_response = requests.get(
                url=url_get_expression_from_hume, headers=headers
            )
            hume_expression_response_json = hume_expression_response.json()
        except Exception as e:
            print("error getting expressions from hume")
            print(e)
        hume_emotions = extract_emotions(hume_expression_response_json)
        print(
            f"--------------------------------hume_expression_response_json----------------------------------------"
        )
        print(hume_emotions)
        print(
            f"--------------------------------hume_expression_response_json----------------------------------------"
        )

        # end-------------------------Getting Expressions From Hume-------------------------#

        is_test_run = False
        if not is_test_run:
            await send_audio_message(
                connection_id,
                doe_lite_response["output"],
                message_id,
                "model_response",
                user_message,
                hume_emotions,
                resource_usage_tracker_id,
            )
    except Exception as e:
        print("facing issues")
        print(f"Exception type: {type(e).__name__}")
        print(f"Exception message: {e}")
        print(f"Exception args: {e.args}")
        import traceback

        print("Traceback details:")
        traceback.print_exc()
    # doe_lite_response = await doe_lite_executor.invoke_async({"input": message})

    return {"response": "Its working", "url_to_stream_spotify_audio_on_user_device": ""}


def send_message(connection_id, message, message_id, message_type):
    gatewayapi = boto3.client(
        "apigatewaymanagementapi",
        endpoint_url="https://hovocj1eqg.execute-api.us-east-1.amazonaws.com/Dev",
    )
    gatewayapi.post_to_connection(
        ConnectionId=connection_id,
        Data=json.dumps(
            {
                "message": message,
                "message_id": message_id,
                "message_type": message_type,
            }
        ),
    )


async def send_audio_message(
    connection_id,
    doe_lite_response,
    message_id,
    message_type,
    user_message,
    user_emotions,
    resource_usage_tracker_id,
):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/CwhRBWXzGAHq8TQ4Fs17"
    headers = {
        "xi-api-key": os.getenv("ELEVEN_LABS_API_KEY"),
        "Content-Type": "application/json",
    }

    audio_text = await change_text_for_audio(
        doe_lite_response, user_message, user_emotions, resource_usage_tracker_id
    )

    payload = {
        "text": audio_text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.8},
    }

    response = requests.post(url, json=payload, headers=headers)

    gatewayapi = boto3.client(
        "apigatewaymanagementapi",
        endpoint_url="https://hovocj1eqg.execute-api.us-east-1.amazonaws.com/Dev",
    )
    if response.status_code != 200:
        gatewayapi.post_to_connection(
            ConnectionId=connection_id,
            Data=json.dumps(
                {
                    "message": audio_text,
                    "message_id": message_id,
                    "message_type": message_type,
                }
            ),
        )
    else:
        filename = str(uuid.uuid4()) + ".mp3"
        audio_url = upload_blob_to_s3(response.content, "talk-mode", "audio", filename)
        gatewayapi.post_to_connection(
            ConnectionId=connection_id,
            Data=json.dumps(
                {
                    "message": audio_text,
                    "message_id": message_id,
                    "audio_url": audio_url,
                    "message_type": message_type,
                }
            ),
        )
