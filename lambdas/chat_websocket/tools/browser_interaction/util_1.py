import requests
import time
import json
import logging
import os
from datetime import datetime
import uuid
from dotenv import load_dotenv
import re

# Load environment variables (for API keys)
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("automation_pipeline")

# Fixed server address - change this to your actual server address
SERVER_URL = "http://100.26.48.63:8000"

def extract_urls_with_gemini(logs: str) -> list:
    """
    Uses Gemini via OpenRouter to extract important URLs from logs and filters out blacklisted URLs.
    
    Args:
        logs (str): The log data to extract URLs from.
        
    Returns:
        List[str]: A list of extracted full URLs from the logs, excluding blacklisted ones.
        
    Raises:
        Exception: If there's an error in the API call or response.
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY environment variable is not set")
    
    # Define blacklist patterns
    blacklist_patterns = [
        "https://www.browserbase.com/",
        "https://accounts.google.com/RotateCookiesPage",
        "https://ogs.google.com/"
    ]
    
    prompt = f"""
    I need to extract all URLS from the following logs.
    
    LOGS:
    {logs}
    
    Please:
    1. Identify and list all URLs beginning with "https://" that appear in these logs
    2. Focus on websites the user interacted with or that were part of the browsing session
    3. Exclude any internal system URLs, CDNs, or resource links that aren't primary websites
    4. Return the COMPLETE URLs with all parameters, paths, and query strings intact
    5. Return only a simple JSON array of strings containing the full URLs
    6. Do not trim, shorten or modify the URLs in any way
    """
    
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    data = {
        "model": "google/gemini-2.0-pro-exp-02-05:free",
        "messages": [{"role": "user", "content": prompt}],
    }
    
    try:
        logger.info("Gemini is analyzing logs for URLs...")
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data
        )
        
        if response.status_code == 200:
            content = response.json()["choices"][0]["message"]["content"]
            
            # Try to parse as JSON array first
            extracted_urls = []
            try:
                # Find JSON array in the response if it exists
                json_match = re.search(r'\[\s*".*"\s*\]', content, re.DOTALL)
                if json_match:
                    extracted_urls = json.loads(json_match.group(0))
                else:
                    # If no JSON array match, try to extract full URLs with regex
                    extracted_urls = re.findall(r'(https?://[^\s"\'<>\[\](){}]+)', content)
                    extracted_urls = list(set(extracted_urls))  # Remove duplicates
            except json.JSONDecodeError:
                # Fallback extraction if JSON parsing fails
                extracted_urls = re.findall(r'(https?://[^\s"\'<>\[\](){}]+)', content)
                extracted_urls = list(set(extracted_urls))  # Remove duplicates
            
            # Filter out blacklisted URLs
            filtered_urls = []
            for url in extracted_urls:
                should_include = True
                for pattern in blacklist_patterns:
                    if url.startswith(pattern):
                        should_include = False
                        logger.info(f"Filtered out blacklisted URL: {url}")
                        break
                if should_include:
                    filtered_urls.append(url)
            
            logger.info(f"Extracted {len(extracted_urls)} URLs, {len(filtered_urls)} after filtering")
            return filtered_urls
            
        else:
            raise Exception(
                f"API request failed with status code {response.status_code}: {response.text}"
            )
    except requests.exceptions.RequestException as e:
        raise Exception(f"Error querying Gemini: {str(e)}")
    except Exception as e:
        raise Exception(f"Error processing Gemini response: {str(e)}")

def process_action_with_gpt(action_message, temperature=0):
    """
    Process an action message using GPT to make it more user-friendly.
    
    Args:
        action_message (str): The original action message from the server
        temperature (float): Temperature setting for GPT
        
    Returns:
        str: The processed and improved action message
    """
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import HumanMessage
    
    logger.info("Processing action message with GPT")

    # Use OpenAI's GPT-4-mini
    gpt = ChatOpenAI(
        model="gpt-4o-mini",  
        temperature=temperature,
        max_retries=4
    )

    # Create the prompt
    prompt = f"""
You are an AI assistant helping users complete actions in a browser automation system.
The system has generated an action message that the user needs to follow.
Your task is to rephrase and improve it.

Original action message:
-----
{action_message}
-----

Make it:
1. More user-friendly.
2. Clearer and easier to follow.
3. Well-structured (use markdown if helpful).
4. Keeping all essential details.

**Additional Rules:**  
- For ANY login issues, authentication problems, or credential failures, simply respond with:
  **"You need to log in to [site]. Go to this browser URL and complete the action."**
- Never explain why login failed or what went wrong with credentials.
- **Make sure to deduce the site from the message** and include it in the response if possible.
- DO NOT SHARE THE CREDENTIALS WHICH WERE TRIED FOR LOGIN. Never repeat back email addresses or usernames that were attempted.
- If the site is unclear, provide a general login instruction.
- When login forms request additional information, do not mention specific fields - just indicate login is required.
- Always forward the browser URL and never include session IDs in your response.
- For non-login actions, first clearly state what action is needed, then add "Go to this browser URL and complete the action."

Output ONLY the improved message without explanations.
"""

    # Process with GPT
    try:
        response = gpt.invoke([HumanMessage(content=prompt)])
        processed_message = response.content if hasattr(response, "content") else str(response)
        logger.info("GPT successfully processed the action message")
        return processed_message
    except Exception as e:
        logger.error(f"Error processing with GPT: {str(e)}")
        return f"{action_message}\n\n(Note: AI processing failed, showing original message)"

def run_automation(user_id, query, polling_interval=1.0, use_gpt=True, task_id=None):
    """
    Run a browser automation query and handle the complete flow.
    
    Args:
        user_id (str): The user ID to associate with this automation
        query (str): The automation query to execute
        polling_interval (float): How often to check for status updates in seconds
        use_gpt (bool): Whether to use GPT to process action messages
        task_id (str, optional): If provided, skips task creation and uses this ID
        
    Returns:
        dict: The result of the automation task, or error information
    """
    logger.info(f"Starting automation for user: {user_id}")
    logger.info(f"Query: {query}")
    
    try:
        # Initiate the task if task_id is not provided
        if task_id is None:
            response = requests.post(
                f"{SERVER_URL}/run_query",
                json={"user_id": user_id, "query": query}
            )
            
            if response.status_code != 200:
                logger.error(f"Error initiating task: {response.status_code} - {response.text}")
                return {
                    "success": False,
                    "error": f"Failed to initiate task: {response.status_code}",
                    "details": response.text
                }
            
            task_data = response.json()
            task_id = task_data["task_id"]
            logger.info(f"Task initiated with ID: {task_id}")
        else:
            logger.info(f"Using provided task ID: {task_id}")
        
        # Poll for task status updates
        running = True
        last_status = None
        result = {"success": False}
        session_id = None
        
        while running:
            # Wait for the specified polling interval
            time.sleep(polling_interval)
            
            # Get task status
            response = requests.get(f"{SERVER_URL}/task_status/{task_id}")
            
            if response.status_code != 200:
                logger.error(f"Error checking task status: {response.status_code} - {response.text}")
                return {
                    "success": False,
                    "error": f"Failed to check task status: {response.status_code}",
                    "details": response.text
                }
            
            task_data = response.json()
            print(f"Task Status: {json.dumps(task_data, indent=2)}")
            current_status = task_data["status"]
            
            # Store session_id if available
            if "session_id" in task_data and task_data["session_id"]:
                session_id = task_data["session_id"]
            
            # Only log if status changed
            if current_status != last_status:
                logger.info(f"Task {task_id} status update: {current_status}")
                logger.info(f"Message: {task_data.get('message', 'No message')}")
                last_status = current_status
            
            # Check if standard input is required
            if current_status == "INPUT_REQUIRED" and task_data.get("input_required", False):
                question = task_data.get("input_question", "Input required:")
                logger.info(f"Input required: {question}")
                
                # Get input from the user
                user_input = input(f"\n[INPUT REQUIRED] {question}\nYour response: ")
                
                # Send the input
                input_response = requests.post(
                    f"{SERVER_URL}/provide_input",
                    json={"task_id": task_id, "input_response": user_input}
                )
                
                if input_response.status_code != 200:
                    logger.error(f"Error providing input: {input_response.status_code} - {input_response.text}")
            
            # Check if action is required
            elif current_status == "ACTION_REQUIRED" and task_data.get("input_required", False):
                original_message = task_data.get("input_question", "Action required:")
                
                # Process the action message through GPT if enabled
                if use_gpt:
                    try:
                        message = process_action_with_gpt(original_message)
                    except Exception as e:
                        logger.error(f"Error processing action message with GPT: {str(e)}")
                        message = original_message
                else:
                    message = original_message
                
                # Display the action message clearly
                print("\n" + "=" * 80)
                print("MANUAL ACTION REQUIRED")
                print("=" * 80)
                print(message)
                print("-" * 80)
                
                # Wait for user to confirm completion
                user_input = input("\nType 'done' when you have completed the task (or 'cancel' to abort): ").strip().lower()
                
                if user_input == 'done' or (user_input != 'cancel' and user_input != ''):
                    if user_input != 'done':
                        logger.info("Invalid input. Assuming 'done'...")
                    
                    # Send confirmation of completion
                    logger.info("Sending 'done' confirmation...")
                    input_response = requests.post(
                        f"{SERVER_URL}/provide_input",
                        json={"task_id": task_id, "input_response": "done"}
                    )
                    
                    if input_response.status_code != 200:
                        logger.error(f"Error providing input: {input_response.status_code} - {input_response.text}")
                
                elif user_input == 'cancel':
                    logger.info("Action cancelled. Aborting task...")
                    return {
                        "success": False,
                        "error": "Action cancelled by user",
                        "status": "CANCELLED"
                    }
            
            # Check if task is completed or failed
            if current_status in ["COMPLETED", "FAILED", "CANCELLED"]:
                if current_status == "COMPLETED":
                    logger.info(f"Task {task_id} completed!")
                    
                    # Return the completion result
                    if "result" in task_data:
                        result = {
                            "success": True,
                            "status": "COMPLETED",
                            "result": task_data.get("result", {}),
                            "session_id": session_id
                        }
                    else:
                        result = {
                            "success": True,
                            "status": "COMPLETED",
                            "result": {},
                            "session_id": session_id
                        }
                else:
                    logger.info(f"Task {task_id} ended with status: {current_status}")
                    logger.info(f"Message: {task_data.get('message', 'No message')}")
                    result = {
                        "success": False,
                        "status": current_status,
                        "error": task_data.get("message", "No message"),
                        "session_id": session_id
                    }
                
                running = False
        
        return result
        
    except Exception as e:
        logger.error(f"Error in automation: {str(e)}")
        return {
            "success": False,
            "error": f"Internal error: {str(e)}",
            "session_id": session_id if 'session_id' in locals() else None
        }

def fetch_session_urls(session_id, polling_interval=1.0, use_gpt=True):
    """
    Fetch URLs from a Browserbase session by starting a new automation task.
    
    Args:
        session_id (str): The session ID to fetch URLs for
        polling_interval (float): How often to check for status updates in seconds
        use_gpt (bool): Whether to use GPT to process action messages
        
    Returns:
        dict: The result of the URL fetching task
    """
    logger.info(f"Starting URL fetch for session: {session_id}")
    
    try:
        # Create a query to fetch URLs
        fetch_query = f"Go to https://www.browserbase.com/sessions/{session_id}, navigate to the Pages tab, and extract all URLs listed"
        user_id = "doe-supreme"  
        
        # Run the automation to fetch URLs
        result = run_automation(
            user_id=user_id,
            query=fetch_query,
            polling_interval=polling_interval,
            use_gpt=use_gpt
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error in URL fetch: {str(e)}")
        return {
            "success": False,
            "error": f"Internal error in URL fetch: {str(e)}"
        }

def scrape_links(user_id, links):
    """
    Scrape a list of URLs using the scrape_links endpoint.
    
    Args:
        user_id (str): User ID for context preservation
        links (list): List of URLs to scrape
        
    Returns:
        dict: Response containing status, message, and S3 locations
    """
    # API endpoint
    url = f"{SERVER_URL}/scrape_links"
    
    # Request payload
    payload = {
        "user_id": user_id,
        "links": links
    }
    
    logger.info(f"Sending request to scrape {len(links)} links...")
    
    # Make the POST request
    response = requests.post(url, json=payload)
    
    # Process the response
    if response.status_code == 200:
        result = response.json()
        logger.info(f"Status: {result['status']}")
        logger.info(f"Message: {result['message']}")
        logger.info(f"Scraped content stored at {len(result['s3_locations'])} locations:")
        for location in result['s3_locations']:
            logger.info(f"- {location}")
        return result
    else:
        logger.error(f"Error: {response.status_code} - {response.text}")
        return {"status": "error", "message": response.text, "s3_locations": []}

def run_complete_pipeline(user_id, query, polling_interval=1.0, use_gpt=True):
    """
    Run the complete pipeline:
    1. Run automation
    2. Fetch session URLs
    3. Extract URLs using AI
    4. Scrape URLs
    5. Return S3 locations
    
    Args:
        user_id (str): User ID for the automation
        query (str): The automation query to execute
        polling_interval (float): How often to check for status updates
        use_gpt (bool): Whether to use GPT to process action messages
        
    Returns:
        dict: The complete pipeline result
    """
    logger.info("=== STARTING COMPLETE PIPELINE ===")
    logger.info(f"User ID: {user_id}")
    logger.info(f"Query: {query}")
    
    # Step 1: Run the main automation
    logger.info("Step 1: Running automation...")
    automation_result = run_automation(
        user_id=user_id,
        query=query,
        polling_interval=polling_interval,
        use_gpt=use_gpt
    )
    
    if not automation_result["success"]:
        logger.error(f"Automation failed: {automation_result.get('error', 'Unknown error')}")
        return {
            "success": False,
            "stage": "automation",
            "error": automation_result.get('error', 'Unknown error'),
            "automation_result": automation_result
        }
    
    logger.info("Automation completed successfully!")
    session_id = automation_result.get("session_id")
    
    if not session_id:
        logger.error("No session ID found in automation result")
        return {
            "success": False,
            "stage": "automation",
            "error": "No session ID found in automation result",
            "automation_result": automation_result
        }
    
    # Step 2: Fetch session URLs
    logger.info(f"Step 2: Fetching URLs for session {session_id}...")
    urls_result = fetch_session_urls(
        session_id=session_id,
        polling_interval=polling_interval,
        use_gpt=use_gpt
    )
    
    if not urls_result["success"]:
        logger.error(f"URL fetch failed: {urls_result.get('error', 'Unknown error')}")
        return {
            "success": False,
            "stage": "url_fetch",
            "error": urls_result.get('error', 'Unknown error'),
            "automation_result": automation_result,
            "urls_result": urls_result
        }
    
    logger.info("URL fetch completed successfully!")
    
    # Step 3: Extract URLs using AI
    logger.info("Step 3: Extracting URLs using AI...")
    result_text = json.dumps(urls_result.get("result", {}))
    
    try:
        extracted_urls = extract_urls_with_gemini(result_text)
        print(extracted_urls)
        
        if not extracted_urls:
            logger.warning("No URLs extracted")
            return {
                "success": False,
                "stage": "url_extraction",
                "error": "No URLs extracted",
                "automation_result": automation_result,
                "urls_result": urls_result
            }
        
        logger.info(f"Extracted {len(extracted_urls)} URLs")
        
    except Exception as e:
        logger.error(f"URL extraction failed: {str(e)}")
        return {
            "success": False,
            "stage": "url_extraction",
            "error": str(e),
            "automation_result": automation_result,
            "urls_result": urls_result
        }
    
    # Step 4: Scrape URLs
    logger.info("Step 4: Scraping URLs...")
    scrape_result = scrape_links(user_id, extracted_urls)
    
    if scrape_result["status"] == "error":
        logger.error(f"URL scraping failed: {scrape_result.get('message', 'Unknown error')}")
        return {
            "success": False,
            "stage": "url_scraping",
            "error": scrape_result.get('message', 'Unknown error'),
            "automation_result": automation_result,
            "urls_result": urls_result,
            "extracted_urls": extracted_urls
        }
    
    logger.info("URL scraping completed successfully!")
    s3_locations = scrape_result.get("s3_locations", [])
    
    # Step 5: Return the complete result
    logger.info("=== PIPELINE COMPLETED SUCCESSFULLY ===")
    return {
        "success": True,
        "automation_result": automation_result,
        "urls_result": urls_result,
        "extracted_urls": extracted_urls,
        "s3_locations": s3_locations
    }

if __name__ == "__main__":
    # Get user inputs
    user_id = input("Enter your user ID: ")
    query = input("Enter your automation query: ")
    
    # Run the complete pipeline
    result = run_complete_pipeline(
        user_id=user_id,
        query=query,
        use_gpt=True
    )
    
    # Output the results
    if result["success"]:
        print("\n=== PIPELINE COMPLETED SUCCESSFULLY ===")
        print(f"Session ID: {result['automation_result'].get('session_id', 'Unknown')}")
        print(f"Extracted URLs: {len(result['extracted_urls'])}")
        print(f"S3 Locations: {len(result['s3_locations'])}")
        
        # Print the actual S3 locations
        print("\nS3 Locations:")
        for location in result["s3_locations"]:
            print(f"- {location}")
    else:
        print("\n=== PIPELINE FAILED ===")
        print(f"Stage: {result.get('stage', 'Unknown')}")
        print(f"Error: {result.get('error', 'Unknown error')}")
        
        
        

