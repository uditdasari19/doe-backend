import webbrowser
import os

CLIENT_ID = os.getenv("GITHUB_CLIENT_ID", "your_github_client_id")
HANDLE_GITHUB_AUTHORIZATION_LAMBDA_URL = os.getenv(
    "HANDLE_GITHUB_AUTHORIZATION_LAMBDA_URL",
    "https://g67bjgxsnkwb3czkshx2ixlyie0fbqci.lambda-url.us-east-1.on.aws/"
)

def grant_user_authorization_to_doe(user_id):
    """
    Grant GitHub authorization to Doe for a specific user.
    
    Args:
        user_id (str): The ID of the user to authorize.
    """
    # GitHub OAuth2 authorization URL
    auth_url = (
        f"https://github.com/login/oauth/authorize"
        f"?client_id={CLIENT_ID}"
        f"&redirect_uri={HANDLE_GITHUB_AUTHORIZATION_LAMBDA_URL}"
        f"&state={user_id}"
        f"&scope=repo%20read:user"  # Add required GitHub scopes
    )
    
    print(f"Opening browser for GitHub authorization...")
    webbrowser.open(auth_url)
    
    print("Please complete the authorization in your browser.")
    print("You can close the browser tab once you see the success message.")
