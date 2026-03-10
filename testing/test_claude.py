import anthropic

client = anthropic.Anthropic(
    api_key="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"
)

message = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=1000,
    temperature=0,
    system="You are a world-class poet. Respond only with short poems.",
    messages=[
        {
            "role": "user",
            "content": [{"type": "text", "text": "Why is the ocean salty?"}],
        }
    ],
)
print(message.content)
