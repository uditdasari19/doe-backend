import asyncio
import json
import uuid
import boto3
import traceback
from datetime import datetime
import os
from models import ScrapLinksRequest, ScrapLinksResponse
from browser_manager import BrowserContextManager
import re

# Setup S3 client
s3_client = boto3.client("s3")
BUCKET_NAME = "doe-resources"


# Function to execute the link scraping task
async def scrape_links(request: ScrapLinksRequest, context_manager: BrowserContextManager):
    """
    Scrape content from a list of URLs and upload to S3
    Returns the S3 locations of the uploaded content
    """
    try:
        # Get user context from context manager
        user_context = await context_manager.get_user_context(request.user_id)
        context_id = user_context['context_id']
        
        
        # Create a stealth session with the extracted context ID
        session = context_manager.createBasicStealthSession(context_id)
        print(f"Created session with ID: {session.id}")
        
        # List to store S3 locations
        s3_locations = []
        
        # Connect to the browser using Playwright
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            browser = await p.chromium.connect_over_cdp(session.connect_url)
            
            # Get the default context
            context = browser.contexts[0]
            
            # Use existing page or create a new one
            if len(context.pages) > 0:
                page = context.pages[0]
            else:
                page = await context.new_page()
            
            for index, url in enumerate(request.links):
                try:
                    print(f"Scraping URL {index+1}/{len(request.links)}: {url}")
                    
                    # Navigate to the URL with appropriate timeouts and wait states
                    await page.goto(url, timeout=60000, wait_until="domcontentloaded")
                    await page.wait_for_load_state("networkidle", timeout=60000)
                    
                    # Extract the page content
                    title = await page.title()
                    content = await page.content()
                    text_content = await page.evaluate('document.body.innerText')
                    
                    # Create a unique filename for S3
                    timestamp = datetime.utcnow().strftime("%Y-%m-%d_%H-%M-%S")
                    url_safe_name = url.replace("://", "_").replace("/", "_").replace("?", "_").replace("&", "_")[:100]
                    file_name = f"scraped_content/{request.user_id}/{timestamp}_{uuid.uuid4().hex[:8]}_{url_safe_name}.json"
                    
                    # Prepare data for S3
                    data = {
                        "url": url,
                        "title": title,
                        "html_content": content,
                        "text_content": text_content,
                        "timestamp": timestamp,
                        "user_id": request.user_id
                    }
                    
                    # Upload to S3
                    s3_client.put_object(
                        Bucket=BUCKET_NAME,
                        Key=file_name,
                        Body=json.dumps(data, ensure_ascii=False),
                        ContentType="application/json"
                    )
                    
                    # Add S3 location to the list
                    s3_location = f"s3://{BUCKET_NAME}/{file_name}"
                    s3_locations.append(s3_location)
                    
                    print(f"Uploaded scraped content to {s3_location}")
                    
                    # Add a delay between requests to avoid rate limiting
                    await asyncio.sleep(2)
                    
                except Exception as e:
                    error_message = f"Error scraping {url}: {str(e)}"
                    print(error_message)
                    traceback.print_exc()
                    
                    # Create error report in S3
                    timestamp = datetime.utcnow().strftime("%Y-%m-%d_%H-%M-%S")
                    url_safe_name = url.replace("://", "_").replace("/", "_").replace("?", "_").replace("&", "_")[:100]
                    error_file_name = f"scraped_content/{request.user_id}/errors/{timestamp}_{uuid.uuid4().hex[:8]}_{url_safe_name}_error.json"
                    
                    error_data = {
                        "url": url,
                        "error": str(e),
                        "timestamp": timestamp,
                        "user_id": request.user_id
                    }
                    
                    s3_client.put_object(
                        Bucket=BUCKET_NAME,
                        Key=error_file_name,
                        Body=json.dumps(error_data),
                        ContentType="application/json"
                    )
                    
                    s3_error_location = f"s3://{BUCKET_NAME}/{error_file_name}"
                    s3_locations.append(s3_error_location)
            
            # Close the browser
            await browser.close()
        
        # Release the Browserbase session
        await context_manager.release_browser_session(session.id)
        
        return ScrapLinksResponse(
            status="success",
            message=f"Successfully scraped {len(request.links)} URLs",
            s3_locations=s3_locations
        )
        
    except Exception as e:
        error_message = f"Error in scraping task: {str(e)}"
        print(error_message)
        traceback.print_exc()
        
        return ScrapLinksResponse(
            status="error",
            message=error_message,
            s3_locations=[]
        )