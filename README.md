# Doe Backend Server

## Chat with Doe Locally Using Doe CLI or Streamlit App

Follow the steps below to set up and interact with Doe using the CLI or Streamlit App:

1. **Set up a Virtual Environment:**

   - Create a virtual environment by running:
     ```bash
     python -m venv venv
     ```
   - Activate the virtual environment:
     ```bash
     source venv/bin/activate
     ```
   - Install the required dependencies:
     ```bash
     pip install -r lambdas/chat_websocket/requirements.txt
     ```

2. **Set up PYTHONPATH:**
   - Run the following command to set up the `PYTHONPATH`. This is necessary because the code in `doe-backend` is designed to run in a Lambda environment, and the imports might not work correctly without this adjustment:
     ```bash
     export PYTHONPATH=./layers/utils/python:./lambdas/chat_websocket:./lambdas/upload_documents:./lambdas/authenticate_chat_websocket
     ```
   - Verify that the path was set correctly by running:
     ```bash
     echo $PYTHONPATH
     ```
     You should see the following output:
     ```bash
     ./layers/utils/python:./lambdas/chat_websocket:./lambdas/upload_documents:./lambdas/authenticate_chat_websocket
     ```
3. **Configure AWS Credentials:**

   - If you haven't already configured AWS credentials, you'll need to set them up. Follow these steps:

     a. Create AWS Access Keys:

     - Log in to the AWS Management Console
     - Navigate to the IAM / Users
     - Click on your username
     - Click on the "Security credentials" tab
     - Scroll to "Access keys" section
     - Click "Create access key"
     - Download the CSV file containing the Access Key ID and Secret Access Key
     - Store the Access Key ID and Secret Access Key safely - you won't be able to see the Secret Access Key again

     b. Configure AWS CLI:

     ```bash
     aws configure
     ```

   - You'll be prompted to enter:
     - AWS Access Key ID (paste from step a)
     - AWS Secret Access Key (paste from step a)
     - Default region (enter `us-east-1`)
     - Default output format (press Enter for None)
   - If you don't have an AWS account or need access, contact mridul@krazimo.com

4a. **Start a Conversation with Doe in Streamlit App:**

- Run the Streamlit App by executing the following command:

  ```bash
  source venv/bin/activate && streamlit run streamlit_app.py
  ```

- If above command fails, try running the following command:
  ```bash
  python -m streamlit run streamlit_app.py
  ```

4b. **Start a Conversation with Doe in CLI (Skip the rest of the steps if you are using Streamlit App):**

- Run the CLI by executing the following command:

  ```bash
  python3 main.py doe
  ```

- If you want to use default user ID and session ID, you can use the following command:

  ```bash
  python3 main.py doe -D
  ```

- To start a new chat with default user ID and session ID, you can use the following command:

  ```bash
  python3 main.py doe -D --option=1
  ```

- To continue an existing chat with default user ID and session ID, you can use the following command:
  ```bash
  python3 main.py doe -D --option=2
  ```
- Any local changes to the Lambda layers, including prompt updates, will be immediately reflected in this conversation.

5. **Upload Local Documents for Context:**

   - The CLI also provides an option to upload local documents that can be used as a source of context. After uploading a document, please note that it may take a few minutes for the long-term memory to be updated with the document context, so Doe may not be able to use information from the documents right away.

6. **Switch Between Web Search Options:**
   - You can use the `!settings` option in CLI to switch between simple web search (default) and the comprehensive web search.

## Setting up Langsmith Tracing for CLI

To use langsmith we need langchain API key.

### How to get langchain api key:

1. Go to smith.langchain.com and sign up/log in using the krazimo gmail account
2. As part of onboarding langsmith will allow you to generate an API key which can be then copied.
3. In case you do not get the onboarding step. You can click on "Set Up Tracking" on the home page under get started to generated API key.

After the API key is obtained, just add these two variables in .env file and the setup is done.

```bash
LANGCHAIN_API_KEY=<api key>
LANGCHAIN_TRACING_V2=true
```

## Setting up Spotify Agent for CLI

To set up the Spotify agent for CLI, follow these steps:

1. **Install mpv:**

   - For audio playback functionality, you need to install mpv. On macOS, you can do this using Homebrew:
     ```bash
     brew install mpv
     ```

2. **Enable Spotify Account for Testing:**

   - Reach out to udit@krazimo.com to enable your Spotify account for testing the Doe application.
   - You'll need to share the email ID associated with your Spotify account.

3. **Authorize Doe to Use Spotify Data:**
   - To authorize Doe to use your Spotify data via CLI, use the `!auth` option and click on `Spotify Authorization` when prompted. This will open a new window in your browser to authorize Doe to access your Spotify account where you can grant the necessary permissions.

## Guidelines for development

1. Always test your APIs locally before creating a pull request
2. Do not merge directly, create a PR and get it reviewed from mridul@krazimo.com
3. Ensure you always work with the virtual env and add any new dependencies to requirements.txt using `pip freeze > requirements.txt` from you virtual env
4. Do not add any sensitive data directly in the code

## Resources

1. [Postman Collection](https://chip-interface.postman.co/workspace/Chip-Interface-Workspace~e92b4e64-c28a-4c8c-b[…]391-4dca-bc72-6e0f5190c936?action=share&creator=33602106)
2. The QA API is hosted at [https://qa.api.chip.inc](https://qa.api.chip.inc)

# Doe Backend API Documentation

## Tables Structure

### Chat Table

- id (String)
- created_at (String)
- title (String)
- user_id (String)

### Message Table

- chat_id (String)
- id (String)
- content (String)
- created_at (String)
- role (String)

### Users Table

- id (String)
- created_at (String)
- email (String)
- email_verified (Boolean)
- name (String)

## ChatBackendStack APIs

### 1. Get All Chats

- Method: GET
- Endpoint: /chats
- Description: Retrieve all chat records for a given user.
- Request Headers:
  - user_id (String): The ID of the user.
  - session_id (String): The session ID for the user.
- Request Example:
  ```json
  {
    "params": {
      "header": {
        "user_id": "user123",
        "session_id": "session456"
      }
    }
  }
  ```
- Response:
  - Status Code: 200 OK
  - Body: A list of chat objects.
- Response Example:
  ```json
  {
    "statusCode": 200,
    "body": "[{\"id\": \"chat1\", \"created_at\": \"2024-07-29T12:34:56Z\", \"title\": \"Chat 1\", \"user_id\": \"user123\"}, ...]"
  }
  ```

### 2. Get Chat Messages

- Method: GET
- Endpoint: /chats/{id}
- Description: Retrieve messages for a specific chat.
- Request Headers:
  - user_id (String): The ID of the user.
  - session_id (String): The session ID for the user.
- Request Path Parameters:
  - id (String): The ID of the chat.
- Request Example:
  ```json
  {
    "params": {
      "header": {
        "user_id": "user123",
        "session_id": "session456"
      },
      "path": {
        "id": "chat1"
      },
      "querystring": {
        "limit": 10,
        "offset": 0
      }
    }
  }
  ```
- Response:
  - Status Code: 200 OK
  - Body: An object containing chat details and its messages.

### 3. Update Chat

- Method: PUT
- Endpoint: /chats/{id}
- Description: Update the title of a specific chat.
- Request Headers:
  - user_id (String): The ID of the user.
  - session_id (String): The session ID for the user.
- Request Path Parameters:
  - id (String): The ID of the chat.
- Request Body:
  - title (String): The new title for the chat.
- Request Example:
  ```json
  {
    "params": {
      "header": {
        "user_id": "user123",
        "session_id": "session456"
      },
      "path": {
        "id": "chat1"
      }
    },
    "body-json": {
      "title": "New Chat Title"
    }
  }
  ```
- Response:
  - Status Code: 200 OK
  - Body: The updated chat object.
- Response Example:
  ```json
  {
    "statusCode": 200,
    "body": "{\"id\": \"chat1\", \"created_at\": \"2024-07-29T12:34:56Z\", \"title\": \"New Chat Title\", \"user_id\": \"user123\"}"
  }
  ```

### 4. Delete Chat

- Method: DELETE
- Endpoint: /chats/{id}
- Description: Delete a specific chat and its associated messages.
- Request Headers:
  - user_id (String): The ID of the user.
  - session_id (String): The session ID for the user.
- Request Path Parameters:
  - id (String): The ID of the chat.
- Request Example:
  ```json
  {
    "params": {
      "header": {
        "user_id": "user123",
        "session_id": "session456"
      },
      "path": {
        "id": "chat1"
      }
    }
  }
  ```
- Response:
  - Status Code: 200 OK
  - Body: A success message indicating the chat and its messages were deleted.
- Response Example:
  ```json
  {
    "statusCode": 200,
    "body": "{\"message\": \"Chat and corresponding messages deleted successfully\"}"
  }
  ```

### 5. Create New Chat

- Method: POST
- Endpoint: /chats
- Description: Create a new chat for a user.
- Request Headers:
  - user_id (String): The ID of the user.
  - session_id (String): The session ID for the user.
- Request Body:
  - title (String): The title of the new chat.
- Request Example:
  ```json
  {
    "params": {
      "header": {
        "user_id": "user123",
        "session_id": "session456"
      }
    },
    "body-json": {
      "title": "New Chat"
    }
  }
  ```
- Response:
  - Status Code: 200 OK
  - Body: The created chat object.
- Response Example:
  ```json
  {
    "statusCode": 200,
    "body": "{\"id\": \"chat2\", \"created_at\": \"2024-07-29T12:36:00Z\", \"title\": \"New Chat\", \"user_id\": \"user123\"}"
  }
  ```

### 6. Add Documents

- Method: POST
- Endpoint: /documents
- Description: Add user's documents to backend (currently supports text files).
- Request Headers:
  - user_id (String): The ID of the user.
  - session_id (String): The session ID for the user.
- Request Body:
  - file_bytes (base64 encoded): The text document file in base64 encoding
- Request Example:
  ```json
  {
    "params": {
      "header": {
        "user_id": "user123",
        "session_id": "session456"
      },
      "querystring": {
        "id": "chatId",
        "file_name": "exampleFile.pdf"
      }
    },
    "body-json": {
      "file_bytes": "...",
      "file_ext": "pdf"
    }
  }
  ```
- Response:
  - Status Code: 200 OK
  - Body: Ingestion confirmation message.
- Response Example:
  ```json
  {
    "statusCode": 200,
    "body": "ingested successfully"
  }
  ```

## Common Error Responses

- 401 Unauthorized:
  ```json
  {
    "statusCode": 401,
    "body": "Unauthorized access"
  }
  ```
- 400 Bad Request:
  ```json
  {
    "statusCode": 400,
    "body": "{\"error\": \"Missing 'id' in request path\"}"
  }
  ```
- 404 Not Found:
  ```json
  {
    "statusCode": 404,
    "body": "{\"error\": \"Operation failed\"}"
  }
  ```
- 500 Internal Server Error:
  ```json
  {
    "statusCode": 500,
    "body": "{\"error\": \"Failed to delete chat and corresponding messages\"}"
  }
  ```

## ChatWebsocket API Documentation

### Connection Details

- API Endpoint: wss://hovocj1eqg.execute-api.us-east-1.amazonaws.com/QA
- Headers or Query Parameters:
  - user_id: The unique identifier for the user.
  - session_id: The unique identifier for the session.
- Query Parameters:
  - chat_id: The unique identifier for the chat.

### Usage

1. Establish a WebSocket Connection via $connect route

   - Connect to the WebSocket API using the endpoint provided above, ensuring the required headers or query parameters are included.
   - Sample Request:
     ```
     wss://hovocj1eqg.execute-api.us-east-1.amazonaws.com/QA?user_id=user123&session_id=session456&chat_id=chat789
     ```
   - Sample Response:
     ```json
     {
       "message": "Connected successfully",
       "connection_id": "abcdef123456"
     }
     ```

2. Send a text message via receiveMessage route

   - Once the connection is established, send a message to receive responses from the model.
   - The message_id is used as the unique identifier for the user message in the "Message" DB.
   - This message_id will be included in the websocket response for this message.
   - Optional location parameters (latitude and longitude) can be included for location-based queries.
   - Use the following JSON format:
     ```json
     {
       "action": "receiveMessage",
       "message": "biryani near me along with their address",
       "message_id": "unique-id",
       "latitude": 12.9821249, // Optional: User's latitude
       "longitude": 77.699289 // Optional: User's longitude
     }
     ```
   - Sample Output Response:
     The system will return multiple messages corresponding to the AI model steps before the final response:
     ```json
     {"message": "Searching for biryani restaurants near your location...", "message_id": "unique-id", "message_type": "model_logs"}
     {"message": "Found several options...", "message_id": "unique-id", "message_type": "model_logs"}
     {"message": "Here are some biryani restaurants near you:\n\n1. Meghana Foods - 124/1, Koramangala Industrial Layout\n2. Paradise Biryani - 2nd Floor, Mantri Square Mall\n3. Behrouz Biryani - HSR Layout\n\nWould you like more details about any of these places?", "message_id": "unique-id", "message_type": "model_response"}
     ```

3. Send an audio message via receiveAudioMessage route

   - Use the following JSON format:
     ```json
     {
       "action": "receiveAudioMessage",
       "encoded_audio": "...", // base64 encoded audio data
       "message_id": "unique-id"
     }
     ```
   - Sample Output Response:
     ```json
     {"message": "Processing audio...", "message_id": "unique-id", "message_type": "model_logs"}
     {"message": "Transcribing speech...", "message_id": "unique-id", "message_type": "model_logs"}
     {"message": "I've processed your audio message. You asked about your upcoming schedule. Your calendar shows a team meeting at 2 PM and a dentist appointment at 4:30 PM today.", "message_id": "unique-id", "message_type": "model_response"}
     ```

4. Upload an image via the receiveMessage route

   - Use the following JSON format:
     ```json
     {
       "action": "receiveMessage",
       "message": "What do you see?",
       "message_id": "unique-id",
       "resource_upload": true,
       "resource_type": "image",
       "resource_file_name": "65f521f2cf199d49547157bdbaddab96.jpg" // Name of the uploaded file in S3
     }
     ```
   - Sample Output Response:
     ```json
     {"message": "Analyzing image...", "message_id": "unique-id", "message_type": "model_logs"}
     {"message": "Identifying key elements...", "message_id": "unique-id", "message_type": "model_logs"}
     {
        "message": "The image shows Superman in flight, captured in a close-up view. It's a dynamic shot that really highlights his iconic status as a superhero. You can see his determined expression, his cape billowing behind him, and the sky in the background. It's the kind of image that really captures Superman's power and heroism. Pretty cool, right? It's like you're right there with him as he soars through the air!",
        "message_id": "unique-id",
        "message_type": "model_response"
     }
     ```

5. Upload a video via the receiveMessage route

   - Use the following JSON format:
     ```json
     {
       "action": "receiveMessage",
       "message": "What's happening in this video?",
       "message_id": "unique-id",
       "resource_upload": true,
       "resource_type": "video",
       "resource_file_name": "sunset_timelapse.mp4" // Name of the uploaded file in S3
     }
     ```
   - Sample Output Response:
     ```json
     {"message": "Processing video...", "message_id": "unique-id", "message_type": "model_logs"}
     {"message": "Analyzing content...", "message_id": "unique-id", "message_type": "model_logs"}
     {
        "message": "The video you've shared is a beautiful timelapse of a sunset. It shows the sun gradually descending towards the horizon, painting the sky with vibrant hues of orange, pink, and purple. As time progresses, the colors intensify and then slowly fade to darker blues and purples as night approaches. The foreground appears to be a cityscape or landscape silhouette, adding depth to the scene. It's a mesmerizing display of nature's daily light show!",
        "message_id": "unique-id"
     }
     ```

6. Upload a document via the receiveMessage route
   - Use the following JSON format:
     ```json
     {
       "action": "receiveMessage",
       "message": "Can you summarize this document?",
       "message_id": "unique-id",
       "resource_upload": true,
       "resource_type": "document",
       "resource_file_name": "quarterly_report.pdf" // Name of the uploaded file in S3
     }
     ```
   - Sample Output Response:
     ```json
     {"message": "Analyzing document...", "message_id": "unique-id"}
     {"message": "Extracting key information...", "message_id": "unique-id"}
     {
        "message": "The document you've shared appears to be a quarterly financial report. Here's a summary of its key points:\n\n1. Revenue increased by 15% compared to the same quarter last year.\n2. Operating expenses were reduced by 8% due to cost-cutting measures.\n3. Net profit margin improved from 12% to 18%.\n4. The company launched two new product lines which contributed to 20% of the quarter's revenue.\n5. There's a projected growth of 10-12% for the next quarter.\n6. The report highlights challenges in the supply chain but mentions strategies to mitigate these issues.\n\nOverall, the document paints a positive picture of the company's financial health and future prospects. Would you like me to elaborate on any specific part of the summary?",
        "message_id": "unique-id"
     }
     ```

Note: The action corresponds to the routeKey for the AWS websocket setup. Use receiveMessage for sending a message to the websocket. For resource uploads (images, videos, documents), resource_upload must be set to true, and the resource must be uploaded to S3 before sending a message to the websocket connection. The resource_file_name should be the name of the uploaded file in S3. Currently supported document formats are PDF, DOCX, and TXT.

## Local Development

### Testing chat_websocket Lambda locally

1. Build the Docker image:

```bash
# From project root
docker build -t chat-websocket -f lambdas/chat_websocket/Dockerfile .
```

2. Run the container with required environment variables:

```bash
docker run -p 9000:8080 \
  -e AWS_REGION=us-east-1 \
  -v ~/.aws:/root/.aws:ro \
  --env-file lambdas/chat_websocket/.env \
  chat-websocket
```

3. Test the function in another terminal:

```bash
curl -XPOST "http://localhost:9000/2015-03-31/functions/function/invocations" -d @lambdas/chat_websocket/event.json
```

Note: Make sure you have:

- A `.env` file in `lambdas/chat_websocket/` with required API keys (make sure your AWS credentials are configured as well with AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY in this file)
- An `event.json` file in `lambdas/chat_websocket/` for testing

### Testing execute_code Lambda locally

1. Build the Docker image:

```bash
# From project root
docker build -t execute-code-lambda -f lambdas/execute_code/Dockerfile .
```

2. Run the container:

```bash
docker run -it -p 9000:9000 \
  -v ~/.aws:/root/.aws:ro \
  --entrypoint python3 \
  execute-code-lambda \
  /var/task/local.py
```

3. Test the function in another terminal:

```bash
curl -X POST http://localhost:9000 -H "Content-Type: application/json" -d "$(cat lambdas/execute_code/event.json)"
```

Note: Make sure you have:

- An `event.json` file in `lambdas/execute_code/` for testing

# Lean Execution Server

The final lean execution server is hosted on an EC2 instance. The code is hosted in the `execute_lean_nodejs` directory. Lean uses NodeJS and Express to run the server. Due to the bigger size of lean environment, we have to run the server on an EC2 instance rather than a lambda function due to the size limit of lambda functions.

## Testing execute_lean locally

1. Install lean following https://leanprover-community.github.io/get_started.html
2. Run `cd lambdas/execute_lean/execute_lean_nodejs`
3. Run `npm install`
4. Run `npm run start`
5. Test the function in another terminal, ensure you are in the same directory as the `execute_lean_nodejs` directory
6. Run `npm run test`, Note: Update the `test_client.js` file to include the correct code you want to test

## Lean Execution Server on EC2 deployment

1. SSH into the EC2 instance following the instructions in the [EC2 instance](https://us-east-1.console.aws.amazon.com/ec2/home?region=us-east-1#ConnectToInstance:instanceId=i-07394e4962ea34163)
2. Run the command `./build.sh` to build and deploy the latest lean execution server

## Interrupts System Documentation

The Doe backend includes an interrupts system that allows agents to pause execution and request input from users. This is useful for clarifications, confirmations, or gathering additional information during a conversation.

### How Interrupts Work

1. **Architecture**
   - Interrupts are implemented using DynamoDB to store interrupt states
   - The system uses a polling mechanism with exponential backoff to wait for user responses
   - Interrupts are sent to the frontend via the WebSocket connection
   - Each interrupt has a unique ID and can be of type 'text' or 'choice'

2. **Interrupt Flow**
   ```mermaid
   sequenceDiagram
       Agent->>DynamoDB: Create interrupt record
       Agent->>WebSocket: Send interrupt to frontend via websocket
       WebSocket->>Frontend: Send interrupt to frontend from the websocket message
       Agent->>DynamoDB: Poll for response
       Frontend->>DynamoDB: Update interrupt record
       DynamoDB->>Agent: Return response
   ```

### Using Interrupts

1. **Basic Usage**
   ```python
   from interrupts.utils import wait_for_user_response

   # For text input
   response = wait_for_user_response(
       query_text="What is your name?",
       query_type="text",
       query_description="Please provide your full name"
   )

   # For choice input
   color = wait_for_user_response(
       query_text="What is your favorite color?",
       query_type="choice",
       query_description="Select your preferred color",
       choices=["Red", "Blue", "Green"]
   )
   ```

2. **Creating Custom Interrupt Tools**
   ```python
   from langchain_core.tools import tool
   from interrupts.utils import wait_for_user_response

   @tool
   def fetch_user_preference(
       agent_loop_id: str = None,
       parent_agent_id: str = None,
       token_usage_id: str = None,
   ):
       """Tool to fetch user preferences"""
       response = wait_for_user_response(
           query_text="What is your preference?",
           query_type="text",
           query_description="Please share your preference"
       )
       return response
   ```

### Interrupt Parameters

- **query_text**: The main question or prompt shown to the user
- **query_type**: Either 'text' for free-form input or 'choice' for multiple choice
- **query_description**: Optional context or description for the query
- **choices**: List of options for 'choice' type interrupts
- **interrupt_id**: Optional custom ID for the interrupt (UUID generated if not provided)

### Response Format

The frontend will receive interrupt messages in this format:
```json
{
    "message": {
        "interrupt_id": "uuid-string",
        "query_text": "What is your name?",
        "query_type": "text",
        "query_description": "Please provide your full name",
        "status": "pending_user_response",
        "choices": null
    },
    "message_id": "message-uuid",
    "message_type": "interrupt"
}
```

### Timeout Behavior

- Default timeout is 60 seconds
- Uses exponential backoff for polling
- Returns None if no response is received within timeout
- Initial polling interval is 0.5 seconds, doubles with each attempt

### Best Practices

1. **Error Handling**
   ```python
   response = wait_for_user_response(...)
   if response is None:
       # Handle timeout case
       return "Sorry, didn't receive a response in time"
   ```

2. **Providing Context**
   - Always include clear query_description to help users understand why the interrupt is needed
   - For choice inputs, make options clear and distinct

3. **Timeout Consideration**
   - Consider the complexity of your question when using interrupts
   - Use shorter timeouts for simple queries
   - Handle timeout cases gracefully

### Example Use Cases

1. **Mood Detection**
   ```python
   @tool
   def fetch_users_current_mood():
       """Fetches the current mood of the user"""
       return wait_for_user_response(
           query_text="What is your current mood?",
           query_type="text",
           query_description="This helps me provide more relevant responses"
       )
   ```

2. **Preference Selection**
   ```python
   @tool
   def get_user_preference():
       """Gets user preference from predefined choices"""
       return wait_for_user_response(
           query_text="Select your preference",
           query_type="choice",
           choices=["Option A", "Option B", "Option C"],
           query_description="This will help customize your experience"
       )
   ```
