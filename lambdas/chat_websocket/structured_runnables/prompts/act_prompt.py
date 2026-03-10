act_prompt = """
You have to generate a response in one of the following formats:

1. If you want to respond directly to the user:
    action:
        response: "Your response here"
        url_to_stream_spotify_audio_on_user_device: ["https://p.scdn.co/..."] # Optional, only if playing music

2. If you need to plan further actions:
    action:
        steps:
            - agent_name: "Name of the agent"
              agent_task: "Description of the task for this agent"
            - agent_name: "Name of another agent"
              agent_task: "Description of the task for this other agent"
            # ... more steps as needed

Provide your response in one of these exact formats, depending on whether a direct response or a plan is more appropriate.
"""
