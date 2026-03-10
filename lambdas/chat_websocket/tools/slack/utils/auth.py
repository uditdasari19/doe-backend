import webbrowser
import os

CLIENT_ID = os.getenv("SLACK_CLIENT_ID", "your_slack_client_id")
HANDLE_SLACK_AUTHORIZATION_LAMBDA_URL = os.getenv(
    "HANDLE_SLACK_AUTHORIZATION_LAMBDA_URL",
    "https://g67bjgxsnkwb3czkshx2ixlyie0fbqci.lambda-url.us-east-1.on.aws/"
)

def grant_user_authorization_to_doe(user_id):
    """
    Grant Slack authorization to Doe for a specific user.
    
    Args:
        user_id (str): The ID of the user to authorize.
    """
    # Slack OAuth2 authorization URL
    auth_url = (
        f"https://slack.com/oauth/v2/authorize"
        f"?client_id={CLIENT_ID}"
        f"&redirect_uri={HANDLE_SLACK_AUTHORIZATION_LAMBDA_URL}"
        f"&state={user_id}"
        f"&scope=channels:history%20channels:read%20channels:write%20chat:write%20chat:write.public%20commands%20dnd:read%20dnd:write%20emoji:read%20files:read%20files:write%20im:history%20im:read%20im:write%20links:read%20links:write%20mpim:history%20mpim:read%20mpim:write%20pins:read%20pins:write%20reactions:read%20reactions:write%20reminders:read%20reminders:write%20stars:read%20stars:write%20team:read%20usergroups:read%20users:read%20users:read.email%20users:write"
    )
    
    print(f"Opening browser for Slack authorization...")
    webbrowser.open(auth_url)
    
    print("Please complete the authorization in your browser.")
    print("You can close the browser tab once you see the success message.")
