import logging
import asyncio
from browser_use import Agent, BrowserConfig, Browser
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
import traceback

# Windows-specific fix: Set the ProactorEventLoop policy for subprocesses
if os.name == 'nt':  # Check if running on Windows
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Load environment variables
load_dotenv()
#testing
# Check if the environment variable is being loaded properly
print(f"OPENAI_API_KEY: {os.getenv('OPENAI_API_KEY')}")

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def query_browser(query: str) -> str:
    """
    Query browser using an agent for web automation tasks
    
    Args:
        query (str): Task/query to perform in browser
    Returns:
        str: Results from the browser agent
    """
    print(f"Running query: {query}")
    browser = None
    agent = None
    
    try:
        # Initialize the agent with the query and language model
        browser = Browser(config=BrowserConfig(headless=True))
        agent = Agent(task=query, llm=ChatOpenAI(model="gpt-4o"), browser=browser, validate_output=True)
        
        # Run the agent and get the result
        result = await agent.run()
        
        return result
    except Exception as e:
        logger.error(f"Browser automation error: {str(e)}", exc_info=True)
        print("Error in query_browser:", traceback.format_exc())
        raise
    finally:
        if browser:
            await browser.close()  # Close the browser instance (if there's a close method)

# Main function to handle execution
async def main():
    query = "Search for the latest news on AI advancements"
    try:
        # Call query_browser and await the result
        result = await query_browser(query)
        logger.info(f"Query result: {result}")
    except Exception as e:
        logger.error(f"Error in main function: {str(e)}")

# Entry point for the script
if __name__ == "__main__":
    asyncio.run(main())  # Run the main function with asyncio
