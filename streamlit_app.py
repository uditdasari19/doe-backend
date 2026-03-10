import os
import sys
import io
from contextlib import contextmanager
from datetime import datetime
import re

# Run this file to start the streamlit version of Doe
# `source venv/bin/activate && streamlit run streamlit_app.py`

# Add the project root directory to PYTHONPATH
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

import streamlit as st

# Must be the first Streamlit command
st.set_page_config(page_title="Doe Chat", page_icon="🤖")

import uuid
import json
import boto3
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv("lambdas/chat_websocket/.env", override=True)
from lambdas.create_new_chat.app import lambda_handler as create_new_chat_handler
from lambdas.chat_websocket.app import lambda_handler as chat_websocket_handler
from lambdas.authenticate_chat_websocket.app import lambda_handler as authenticate_chat_websocket_handler
from lambdas.chat_websocket.tools.spotify.utils.auth import (
    grant_user_authorization_to_doe as grant_spotify_authorization,
)
from lambdas.chat_websocket.tools.notion.utils.auth import (
    grant_user_authorization_to_doe as grant_notion_authorization,
)
from lambdas.chat_websocket.tools.miro.utils.auth import (
    grant_user_authorization_to_doe as grant_miro_authorization,
)
from lambdas.chat_websocket.tools.github.utils.auth import (
    grant_user_authorization_to_doe as grant_github_authorization,
)
from lambdas.chat_websocket.tools.gitlab.utils.auth import (
    grant_user_authorization_to_doe as grant_gitlab_authorization,
)
from lambdas.chat_websocket.tools.slack.utils.auth import (
    grant_user_authorization_to_doe as grant_slack_authorization,
)

# Initialize S3 client
s3_client = boto3.client("s3")

st.title("Doe Chat Interface")

def find_urls(text):
    """Find URLs in text using regex."""
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    return re.findall(url_pattern, text)

def upload_file_to_s3(file_blob, folder_name, file_name):
    """Upload a file blob to S3 bucket."""
    bucket_name = "doe-resources"
    object_key = f"{folder_name}/{file_name}"

    try:
        s3_client.put_object(Bucket=bucket_name, Key=object_key, Body=file_blob)
        region = s3_client.meta.region_name
        s3_url = f"https://{bucket_name}.s3.{region}.amazonaws.com/{object_key}"
        print(f"File uploaded to S3: {object_key}")
        return s3_url
    except Exception as e:
        error_msg = f"Error uploading file to S3: {str(e)}"
        st.error(error_msg)
        print(error_msg)
        raise

def call_authenticate_chat_websocket(user_id, session_id, chat_id):
    """Authenticate websocket connection."""
    connection_id = str(uuid.uuid4())
    event = {
        "headers": {
            "user_id": user_id,
            "session_id": session_id,
        },
        "queryStringParameters": {"chat_id": chat_id},
        "requestContext": {"connectionId": connection_id}
    }

    try:
        response = authenticate_chat_websocket_handler(event, None)
        print(f"Authenticated websocket for user: {user_id}")
        return json.loads(response["body"])
    except Exception as e:
        error_msg = f"Authentication error: {e}"
        st.error(error_msg)
        print(error_msg)
        return None

def create_new_chat(user_id, session_id):
    """Create a new chat session."""
    event = {
        "params": {
            "header": {
                "user_id": user_id,
                "session_id": session_id,
            }
        },
        "body-json": {"title": "Streamlit Chat"}
    }

    try:
        response = create_new_chat_handler(event, None)
        print(f"Created new chat for user: {user_id}")
        return json.loads(response["body"])
    except Exception as e:
        error_msg = f"Error creating new chat: {e}"
        st.error(error_msg)
        print(error_msg)
        return None

def process_uploaded_file(file, resource_type, connection_id):
    """Process an uploaded file and send it to Doe."""
    if file is None:
        return
    
    try:
        file_content = file.read()
        file_ext = os.path.splitext(file.name)[1].lower().lstrip(".")
        resource_id = f"{uuid.uuid4()}.{file_ext}"
        
        # Map resource types to S3 folders
        folder_mapping = {
            "document": "documents",
            "image": "images",
            "video": "videos",
            "gif": "gif",
            "audio": "audio"
        }
        
        print(f"Processing {resource_type} file: {file.name}")
        resource_link = upload_file_to_s3(file_content, folder_mapping[resource_type], resource_id)
        
        event = {
            "connectionId": connection_id,
            "body": {
                "message": f"Please analyze this {resource_type}",
                "message_id": str(uuid.uuid4()),
                "isTestRun": True,
                "performComprehensiveWebSearch": False,
                "resource_upload": True,
                "resource_type": resource_type,
                "resource_file_name": resource_id,
                "resource_link": resource_link
            }
        }
        
        response = chat_websocket_handler(event, None)
        print(f"File processed successfully")
        return json.loads(response["body"])
    except Exception as e:
        error_msg = f"Error processing {resource_type}: {e}"
        st.error(error_msg)
        print(error_msg)
        return None

def send_message(connection_id, message):
    """Send a message to Doe and get response."""
    event = {
        "connectionId": connection_id,
        "body": {
            "message": message,
            "message_id": str(uuid.uuid4()),
            "isTestRun": True,
            "performComprehensiveWebSearch": False
        }
    }

    try:
        print(f"Sending message: {message[:50]}...")
        response = chat_websocket_handler(event, None)
        print("Received response from Doe")
        return json.loads(response["body"])
    except Exception as e:
        error_msg = f"Error sending message: {e}"
        st.error(error_msg)
        print(error_msg)
        return None

def main():
    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "connection_id" not in st.session_state:
        st.session_state.connection_id = None
    if "chat_id" not in st.session_state:
        st.session_state.chat_id = None

    # Sidebar for user information and settings
    with st.sidebar:
        st.header("Settings")
        user_id = st.text_input("User ID", value="jordan")
        session_id = st.text_input("Session ID", value="jordansession")
        
        if st.button("Start New Chat"):
            print("Starting new chat session...")
            chat_response = create_new_chat(user_id, session_id)
            if chat_response:
                st.session_state.chat_id = chat_response["id"]
                auth_response = call_authenticate_chat_websocket(user_id, session_id, st.session_state.chat_id)
                if auth_response:
                    st.session_state.connection_id = auth_response["connection_id"]
                    st.session_state.messages = []
                    st.success("New chat started!")
                    print("New chat session initialized successfully")
        
        # Third-party Authorization Section
        st.header("App Authorizations")
        auth_col1, auth_col2 = st.columns(2)
        
        with auth_col1:
            if st.button("Spotify Auth"):
                try:
                    grant_spotify_authorization(user_id)
                    st.success("Spotify authorization initiated")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
            
            if st.button("Notion Auth"):
                try:
                    grant_notion_authorization(user_id)
                    st.success("Notion authorization initiated")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
            
            if st.button("Slack Auth"):
                try:
                    grant_slack_authorization(user_id)
                    st.success("Slack authorization initiated")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        
        with auth_col2:
            if st.button("Miro Auth"):
                try:
                    grant_miro_authorization(user_id)
                    st.success("Miro authorization initiated")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
            
            if st.button("GitHub Auth"):
                try:
                    grant_github_authorization(user_id)
                    st.success("GitHub authorization initiated")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

            if st.button("GitLab Auth"):
                try:
                    grant_gitlab_authorization(user_id)
                    st.success("GitLab authorization initiated")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        
        # File upload section
        st.header("Upload Files")
        uploaded_file = st.file_uploader("Choose a file", type=["txt", "pdf", "docx", "png", "jpg", "jpeg", "gif", "mp4", "mp3"])
        if uploaded_file is not None:
            file_type = st.selectbox(
                "Select file type",
                ["document", "image", "video", "gif", "audio"]
            )
            if st.button("Process File"):
                if st.session_state.connection_id:
                    with st.spinner("Processing file..."):
                        response = process_uploaded_file(uploaded_file, file_type, st.session_state.connection_id)
                        if response:
                            st.session_state.messages.append({"role": "assistant", "content": response["response"]})
                else:
                    st.warning("Please start a new chat first")
                    print("File upload attempted without active chat session")

    # Main chat interface
    if st.session_state.connection_id:
        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])

        # Chat input
        if prompt := st.chat_input("Type your message here..."):
            # Add user message to chat history
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.write(prompt)

            # Get Doe's response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    response = send_message(st.session_state.connection_id, prompt)
                    if response:
                        content = response["response"]
                        st.write(content)
                        st.session_state.messages.append({"role": "assistant", "content": content})
    else:
        st.info("Please start a new chat using the sidebar.")

if __name__ == "__main__":
    main()