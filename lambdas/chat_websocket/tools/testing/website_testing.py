from typing import Optional, List, Dict, Annotated, Union
from dataclasses import dataclass, asdict
from datetime import datetime
import os
import requests
import json
import shutil
import tempfile
import asyncio
from dotenv import load_dotenv
import uuid
from bs4 import BeautifulSoup
import urllib
import boto3
import base64
from PIL import Image, ImageSequence
from openai import OpenAI
s3_client = boto3.client("s3")




# Initialize OpenAI client
client = OpenAI()
MODEL = "gpt-4o-mini"

def extract_frames_from_gif(gif_path, max_frames=100):
    """Extract frames from a GIF file and return their base64 representations.

    Args:
        gif_path: Path to the GIF file.
        max_frames: Maximum number of frames to extract.

    Returns:
        A list of base64-encoded strings representing each frame.
    """
    base64_frames = []

    try:
        with Image.open(gif_path) as gif:
            # Iterate over frames in the GIF
            for i, frame in enumerate(ImageSequence.Iterator(gif)):
                if i >= max_frames:
                    break

                # Convert frame to RGB format
                frame = frame.convert("RGB")

                # Save the frame to memory as a temporary JPEG
                frame_buffer = f"/tmp/frame_{uuid.uuid4().hex}.jpg"
                frame.save(frame_buffer, format="JPEG")

                # Encode the frame in base64
                with open(frame_buffer, "rb") as f:
                    base64_data = base64.b64encode(f.read()).decode("utf-8")
                    base64_frames.append(base64_data)

                # Remove the temporary frame
                os.remove(frame_buffer)

    except Exception as e:
        print(f"Error extracting frames from GIF: {e}")

    return base64_frames


def summarize_gif_context(gif_path, output_dir="/tmp"):
    """Extracts frames from a GIF and generates a summary of its context.

    Args:
        gif_path: Path to the GIF to be processed.
        output_dir: Directory to save the downloaded GIF (default is "/tmp").

    Returns:
        A textual summary of the GIF.
    """
    print(f"Analyzing GIF: {gif_path}")

    # Step 1: Extract frames from the GIF
    base64_frames = extract_frames_from_gif(gif_path)

    if not base64_frames:
        return "Failed to extract frames from the GIF."

    # Step 2: Generate a summary with visual context using OpenAI GPT
    print(f"Generating summary for GIF: {gif_path}")
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": """You are an assistant generating a summary for a GIF. Use the provided frames to analyze and describe the GIF's visual context. Respond in Markdown.""",
            },
            {
                "role": "user",
                "content": [
                    "Here are the frames from the GIF:",
                    *map(
                        lambda x: {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpg;base64,{x}",
                                "detail": "low",
                            },
                        },
                        base64_frames,
                    ),
                ],
            },
        ],
        temperature=0,
    )

    # Step 3: Return the generated summary
    return response.choices[0].message.content

def is_valid_gif(file_path):
    """Checks if the file at file_path is a valid GIF."""
    try:
        with open(file_path, "rb") as file:
            header = file.read(6)
            return header in [b"GIF89a", b"GIF87a"]
    except Exception as e:
        print(f"Error validating GIF: {e}")
        return False

def download_gif(url, output_dir="/tmp"):
    """Downloads a GIF from the given URL or S3 link and saves it locally."""
    try:
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)

        # Generate a unique filename for the GIF
        gif_filename = os.path.join(output_dir, f"{uuid.uuid4().hex}.gif")

        if url.startswith("https://") and "s3" in url:
            print(f"Downloading GIF from S3: {url}")
            bucket_name, object_key = parse_s3_url(url)
            print("we figured it is S3")
            print(bucket_name, object_key)
            with open(gif_filename, "wb") as gif_file:
                s3_client.download_fileobj(bucket_name, object_key, gif_file)

        else:
            print(f"Downloading GIF from URL: {url}")
            response = requests.get(url, stream=True, allow_redirects=True)

            # Check for a successful response
            if response.status_code == 200:
                with open(gif_filename, "wb") as gif_file:
                    for chunk in response.iter_content(chunk_size=1024):
                        if chunk:
                            gif_file.write(chunk)
            else:
                return f"Failed to download GIF. HTTP Status Code: {response.status_code}"

        # Validate the downloaded file
        if is_valid_gif(gif_filename):
            print(f"GIF downloaded successfully: {gif_filename}")
            return gif_filename
        else:
            os.remove(gif_filename)  # Delete invalid file
            return "The downloaded file is not a valid GIF."

    except Exception as e:
        return f"An error occurred while downloading the GIF: {e}"

def parse_s3_url(s3_url):
    s3_url = urllib.parse.unquote_plus(s3_url.replace("https://", ""))
    parts = s3_url.split("/")
    bucket_name = parts[0].split(".")[0]
    object_key = "/".join(parts[1:])
    return bucket_name, object_key



load_dotenv()

# Data Models
@dataclass
class TestCaseModel:
    title: str
    description: str
    action: str
    expected_result: str
    
    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "description": self.description,
            "action": self.action,
            "expected_result": self.expected_result,
        }

class TestExecutionResult:
    def __init__(self, 
                 test_title: str, 
                 step_action: str, 
                 step_expected: str, 
                 actual_result: str, 
                 passed: bool,
                 timestamp: str):
        self.test_title = test_title
        self.step_action = step_action
        self.step_expected = step_expected
        self.actual_result = actual_result
        self.passed = passed
        self.timestamp = timestamp

    def to_dict(self) -> dict:
        return {
            "test_title": self.test_title,
            "step_action": self.step_action,
            "step_expected": self.step_expected,
            "actual_result": self.actual_result,
            "passed": self.passed,
            "timestamp": self.timestamp
        }
        
                
def analyze_website_content(website_url: str) -> Dict:
    response = requests.get(website_url)
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        return {
            "title": soup.title.string if soup.title else "No Title",
            "forms": [form['action'] if 'action' in form.attrs else "No action" for form in soup.find_all('form')],
            "links": [a['href'] for a in soup.find_all('a', href=True)],
            "images": [img['src'] for img in soup.find_all('img', src=True)]
        }
    else:
        raise Exception(f"Failed to fetch website content: {response.status_code}")
    
    


    

def generate_test_cases(website_url: str, website_content: str) -> List[TestCaseModel]:
    """
    Sends a query to the Gemini 1.5 Pro model via OpenRouter API and returns structured test cases.
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY environment variable is not set")

    system_prompt = f"""
    Generate comprehensive and detailed test cases for the website at {website_url}. Keep already extracted Website Content in mind {website_content} .
    
    Generate comprehensive test cases directly relevant to this website. 
    Include actions like interacting with forms, navigating using links, verifying images, and testing any specific functionality visible in the website's structure. Do not include generic test cases.
    Generate a maximum of 3 testcases, so make sure actions do not overlap.
    
    Use the following guidelines when creating test cases:

    1. **Action Steps Must Include Complete URLs**
       - Every action step MUST start with the complete URL context.
       - For example: 'Go to https://example.com and click on the login button' instead of just 'Click on the login button.'

    2. **Detail Each Step Thoroughly**
       - Actions should be extremely specific and detailed.
       - For navigation, include both the starting and destination URLs (e.g., 'From https://example.com, navigate to https://example.com/login').
       - For forms, buttons, or links, specify the exact page where they are located and describe the action clearly.
       - For each action attach the expected outcome in the action too.

    3. **Include Expected Outcomes**
       - For every action step, provide an expected outcome (e.g., 'The login page should load successfully, and the user should see a form with email and password fields').

    4. **Structure and Categorization**
       - Group test cases into logical categories: Functional, UX, or Security.
       - Each test case should have:
         - **Title**: A short, descriptive title.
         - **Description**: A brief explanation of the test case objective.
         - **Steps**: A list of detailed action steps and their expected results.

    5. **Focus Areas**
       - Ensure test cases validate core functionality, such as navigation, forms, buttons, and user workflows.
       - Make sure that you DO NOT create Test cases like :
            - Test Responsiveness of the Web Form at Various Screen Sizes.Resize the browser to a desktop resolution (e.g., 1920x1080), then to a tablet resolution (e.g., 768x1024), and finally to a mobile resolution (e.g., 375x667)

    6. **No Hallucination**
       - Do NOT assume or make up details about the website's content or structure. Use the actual HTML content to understand the page structure and elements.

    7. **JSON Output Format**
       - Return the test cases in this JSON structure:
         ```json
         {{
           "test_cases": [
             {{
               "title": "Test case title",
               "description": "Brief description of the test case",     
               "action": "Complete URL context, e.g., 'Go to https://example.com and click login button to see if login occurs'",
               "expected_result": "Expected outcome of the action"
               
             }}
           ]
         }}
         ```
    """

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "openai/gpt-4o-2024-11-20",
        "messages": [
            {"role": "system", "content": system_prompt},
        ]
    }

    try:
        print("Generating test cases .....")
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data
        )

        if response.status_code == 200:
            content = response.json()["choices"][0]["message"]["content"]
            json_str = content[content.find("{"):content.rfind("}") + 1]
            test_cases_data = json.loads(json_str)

            # Validate and process test cases
            test_cases = []
            for tc in test_cases_data["test_cases"]:
                test_cases.append(TestCaseModel(
                    title=tc["title"],
                    description=tc["description"],
                    action=tc['action'],
                    expected_result=tc['expected_result'],
                ))

            return test_cases
        else:
            raise Exception(f"API request failed with status code {response.status_code}: {response.text}")

    except Exception as e:
        raise Exception(f"Error in test case generation: {str(e)}")

def execute_test_step(action: str) -> dict:
    """Execute a single test step by making a POST request to the test execution endpoint."""
    try:
        print(f"Executing action: {action}")
        # Endpoint for executing tests
        test_execution_endpoint = "http://54.196.230.59:8000/run-tests"
        # test_execution_endpoint = "http://localhost:8000/run-tests"

        # Make the POST request
        response = requests.post(
            test_execution_endpoint,
            headers={"Content-Type": "application/json"},
            data=json.dumps(action)
        )
        
        # Process the response
        if response.status_code == 200:
            result = response.json()
            print(result)
            return result
        else:
            passed = False
            actual_result = f"Failed to execute step: {response.status_code}, {response.text}"
    except Exception as e:
        print(e)


def execute_test_cases(test_cases: List[TestCaseModel]) -> Dict:
       
    all_results = []
    for i, test_case in enumerate(test_cases, start=1):
        print(f"\nExecuting test case: {test_case.title}")

        result = execute_test_step(test_case.action)
        all_results.append(result)

    
    return {
        "execution_results": all_results
    }



def preserve_test_cases_with_s3_paths_and_gif_summary(final_results: Union[str, Dict]) -> List[Dict]:
    # Parse the string into a dictionary if it's not already a dictionary
    if isinstance(final_results, str):
        final_results = json.loads(final_results)
    
    test_cases = final_results.get("generated_test_cases", [])
    execution_results = final_results.get("execution_results", {}).get("execution_results", [])
    
    # Add the S3 path from execution_results to each corresponding test case
    for tc, er in zip(test_cases, execution_results):
        tc["s3_path"] = er.get("agent_history_path", "No S3 path found")
        tc["summary"] = summarize_gif_context(download_gif(tc["s3_path"]))
        tc["conversation"] = er.get("conversation")
    
    return test_cases



def validate_test_case(test_execution):
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY environment variable is not set")

    system_prompt = f"""
                    Formulate context of what occurred using summary and conversation.
                    Now try to deduce if the context is comparable to expected output. Be a little leniant while comparing.
                    Provide the comparison result as PASSED or FAILED.
                    {test_execution}
                    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "openai/gpt-4o-2024-11-20",
        "messages": [
            {"role": "system", "content": system_prompt},
        ]
    }
    response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data
        )
    if response.status_code == 200:
        content = response.json()["choices"][0]["message"]["content"]
        print(content) 
        return content   


def generate_and_execute_testcases(website_url: str) -> str:
    """
    Generate and execute test cases for a given website link.
    
    Args:
        website_url (str): The website URL to test
        
    Returns:
        str: JSON string containing both the generated test cases and their execution results
    """
    try:
        # Step 1: Analyze Website Content
        website_content = analyze_website_content(website_url)
        
        # Step 2: Generating Test Cases
        print(f"Generating test cases for website: {website_url}")
        test_cases = generate_test_cases(website_url, website_content)
        print("\nGenerated test cases:")
        for tc in test_cases:
            print(tc)
        
        # Step 3: Execute test cases
        print("\nExecuting generated test cases...")
        execution_results = execute_test_cases(test_cases)
        print(execution_results)
        # Step 3: Combine results
        final_result = {
            "generated_test_cases": [tc.to_dict() for tc in test_cases],
            "execution_results": execution_results
        }
        
        return json.dumps(final_result, indent=2)
        
    except Exception as e:
        error_msg = f"Error in website test suite: {str(e)}"
        print(error_msg)
        return json.dumps({"error": error_msg})    

def run_website_test_suite(website_url):
    """Main function to run the test suite"""
# #   website_url = "https://web-projects-codegen.s3.us-east-1.amazonaws.com/project_18eb7e33ada548d091403c23c729d0bb/index.html"  # Change this to the website you want to test
#     website_url = 
    
    test_execution = preserve_test_cases_with_s3_paths_and_gif_summary(generate_and_execute_testcases(website_url))
    return validate_test_case(test_execution)
    # print(test_execution)
    
    # print(preserve_test_cases_with_s3_paths(final_results))


if __name__ == "__main__":
    run_website_test_suite("https://www.saucedemo.com/")
# import os

# current_path = os.getcwd()
# print(current_path)