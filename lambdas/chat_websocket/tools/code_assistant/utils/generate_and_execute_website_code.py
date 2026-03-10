import textwrap
import uuid
import boto3

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
# import undetected_chromedriver as uc
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time
from llm_config import get_llm, ModelName
from tools.code_assistant.utils.compile_and_execute_code import retry_code_generation
from tools.code_assistant.utils.visualizations_checker import check_visualizations
from tools.code_assistant.utils.website_checker import execute_website_testing

 # Upload files to S3
s3 = boto3.client("s3")
bucket_name = "web-projects-codegen"

def take_website_screenshot(url: str, wait_time: int = 2) -> bytes:
    """
    Take a screenshot of the website using selenium webdriver.
    
    Args:
        url (str): The URL of the website to screenshot
        wait_time (int): Time to wait for the page to load in seconds
        
    Returns:
        bytes: The screenshot as PNG bytes
    """
    # Previous implementation using undetected-chromedriver:
    # options = uc.ChromeOptions()
    # options.add_argument("--headless")
    # options.add_argument("--no-sandbox") 
    # options.add_argument("--disable-dev-shm-usage")
    # options.add_argument("--window-size=1920,1080")
    # driver = uc.Chrome(options=options, use_subprocess=False)

    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    service = Service()
    driver = webdriver.Chrome(service=service, options=options)
    try:
        driver.get(url)
        time.sleep(wait_time)  # Wait for any animations/content to load
        screenshot = driver.get_screenshot_as_png()

        print(f"Screenshot taken", end="\n\n")
        return screenshot
    except Exception as e:
        print(f"Error taking screenshot: {e}")
        raise Exception(f"Failed to take screenshot: {str(e)}")
    finally:
        driver.quit()

def upload_and_get_website_screenshot_url(html_url: str, base_path: str, project_id: str, html_file_name: str) -> str:
    """Upload the generated code to S3 and return the website URL"""
    website_screenshot_url = f"{base_path}/screenshots/{html_file_name}.png"
    s3_key = generate_path_for_s3(project_id, f"screenshots/{html_file_name}.png")
    screenshot = take_website_screenshot(html_url)

    try:
        print(f"Uploading screenshot to S3: {s3_key}")
        s3.put_object(
            Bucket=bucket_name,
            Key=s3_key,
            Body=screenshot,
            ContentType="image/png"
        )
    except Exception as e:
        raise Exception(f"Failed to upload screenshot to S3: {str(e)}")
    return website_screenshot_url

def generate_path_for_s3(project_id: str, filename: str) -> str:
    return f"project_{project_id}/{filename}"

def find_html_files(code: str) -> list[str]:
    """Find all HTML files in the generated code."""
    html_files = []
    files = code.split("# --- END OF FILE ---")
    for file_content in files:
        lines = file_content.strip().split("\n")
        if not lines or not lines[0].startswith("# File:"):
            continue
        filename = lines[0].replace("# File:", "").strip()
        if filename.endswith(".html"):
            html_files.append(filename)
    return html_files


def generate_website_code(
    query: str,
    llm,
    last_error: str = None,
    previous_code: str = None,
) -> dict:
    """Generate website code (HTML, CSS, JS) using the LLM"""
    error_context = ""
    if last_error:
        error_context += f"\nPrevious error: {last_error}"
    if previous_code:
        error_context += f"\nPrevious code attempt:\n{previous_code}"

    prompt = f"""
You are an expert web developer. Generate website code based on the following query:

{query}{error_context}

Important:

- Generate HTML, CSS and JavaScript code for a static website
- Ensure proper indentation and formatting
- Provide only the code without any explanations or surrounding markdown
- Each file should start with '# File: <filename>' on the first line
- Separate different files with the delimiter '# --- END OF FILE ---'
- The main entry point should be index.html
- CSS files should be in a css/ folder
- JavaScript files should be in a js/ folder
- Return only the extracted and formatted code, without any additional text or explanations

Example structure:
# File: index.html
<!DOCTYPE html>
<html>
<head>
    <link rel="stylesheet" href="css/styles.css">
    <script src="js/scripts.js" defer></script>
    <title>Example Page</title>
</head>
<body>
    <h1>Welcome</h1>
    <button onclick="handleClick()">Click me</button>
</body>
</html>
# --- END OF FILE ---

# File: css/styles.css
body {{
    font-family: Arial, sans-serif;
}}
h1 {{
    color: blue;
}}
# --- END OF FILE ---

# File: js/scripts.js
function handleClick() {{
    alert('Button clicked!');
}}
# --- END OF FILE ---
"""

    try:
        response = llm.invoke(prompt)
        code = textwrap.dedent(response.content.strip())

        # Generate unique project ID
        project_id = uuid.uuid4().hex
        project_path = f"project_{project_id}"

        # Split code into separate files and upload each
        files = code.split("# --- END OF FILE ---")
        for file_content in files:
            lines = file_content.strip().split("\n")
            if not lines or not lines[0].startswith("# File:"):
                continue

            filename = lines[0].replace("# File:", "").strip()
            content = "\n".join(lines[1:])

            # Set content type based on file extension
            content_type = "text/html"
            if filename.endswith(".css"):
                content_type = "text/css"
            elif filename.endswith(".js"):
                content_type = "application/javascript"
            print(f"Uploading {project_path}/{filename} to S3")
            s3_path = generate_path_for_s3(project_id, filename)
            s3.put_object(
                Bucket=bucket_name,
                Key=s3_path,
                Body=content,
                ContentType=content_type,
            )

        # Generate base URL for the website
        base_url = f"https://{bucket_name}.s3.amazonaws.com/{project_path}"
        website_url = f"{base_url}/index.html"
        print(f"Generated website URL: {website_url}", end="\n\n")
        try:
            all_html_files = find_html_files(code)
            print(f"All HTML files: {all_html_files}")
            website_screenshot_urls = [upload_and_get_website_screenshot_url(f"{base_url}/{html_file}", base_url, project_id, html_file) for html_file in all_html_files]
            print(f"Website screenshot URLs: {website_screenshot_urls}")
            
            # Validate the screenshot against user requirements
            # visualization_check = check_visualizations(
            #     visualization_urls=website_screenshot_urls,
            #     query=query
            # )

            # print("================================================")
            # print(f"Visualization check: {visualization_check} for query: {query} with screenshot: {website_screenshot_urls}")
            # print("================================================")
            
            # if not visualization_check["are_visualizations_complete"]:
            #     return {
            #         "error": f"Generated website does not match requirements: {visualization_check['missing_details']}",
            #         "generated_code": code,
            #         "website_url": website_url
            #     }
            website_testing_check = execute_website_testing(website_url)
            if not website_testing_check["are_testcases_passing"]:
                return {
                    "error": f"Generated website does not match requirements and fails the following testcases: {website_testing_check['missing_details']}",
                    "generated_code": code,
                    "website_url": website_url
                }

        except Exception as e:
            raise Exception(f"Failed to take screenshot or validate website: {str(e)}")

        return {
            "generated_code": code,
            "website_url": website_url,
            "error": None
        }

    except Exception as e:
        return {"error": str(e), "generated_code": code if "code" in locals() else None}


def generate_and_execute_website_code(query: str) -> dict:
    """
    Generate website code based on the given query using an LLM.

    Args:
        query (str): The query describing the desired website.

    Returns:
        dict: Dictionary containing generated code, website URL and any errors
    """
    llm = get_llm(model=ModelName.OPENAI_MINI_LATEST)

    return retry_code_generation(
        query=query, generator_func=generate_website_code, llm=llm
    )


# print(
#     generate_and_execute_website_code(
#         """Generate a landing page website for a saas product with the following pages:

# Home page - Which describes about the product
# About page - Has some description about the company and the founders
# Contact page - with a contact form"""
#     )
# )
