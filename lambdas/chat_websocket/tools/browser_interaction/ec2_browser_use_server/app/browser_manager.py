from dotenv import load_dotenv
import os
import asyncio
import json
from typing import Optional, Dict
from browserbase import Browserbase
from browser_use import Agent, Browser, BrowserConfig, Controller, ActionResult
from browser_use.browser.context import BrowserContext, BrowserContextConfig, BrowserSession
from playwright.async_api import Page, BrowserContext as PlaywrightContext
import logging
import requests

# ExtendedBrowserSession and custom context class
class ExtendedBrowserSession(BrowserSession):
    """Extended version of BrowserSession that includes current_page"""
    def __init__(
        self,
        context: PlaywrightContext,
        cached_state: Optional[dict] = None,
        current_page: Optional[Page] = None
    ):
        super().__init__(context=context, cached_state=cached_state)
        self.current_page = current_page

class UseBrowserbaseContext(BrowserContext):
    async def _initialize_session(self) -> ExtendedBrowserSession:
        """Initialize a browser session using existing Browserbase page.

        Returns:
            ExtendedBrowserSession: The initialized browser session with current page.
        """
        # The key fix: directly use the browser property which is already available
        # in the parent BrowserContext class
        playwright_browser = await self.browser.get_playwright_browser()
        context = await self._create_context(playwright_browser)
        self._add_new_page_listener(context)

        self.session = ExtendedBrowserSession(
            context=context,
            cached_state=None,
        )

        # Get existing page or create new one
        self.session.current_page = context.pages[0] if context.pages else await context.new_page()

        # Initialize session state
        self.session.cached_state = await self._update_state()

        return self.session

class BrowserContextManager:
    """Manages browser contexts for different users"""
    
    def __init__(self):
        """Initialize the context manager"""
        self.user_contexts: Dict[str, Dict] = {}
        self.user_contexts_file = "user_contexts.json"
        self.load_contexts()
        load_dotenv()
        self.bb = Browserbase(api_key=os.environ["BROWSERBASE_API_KEY"])
        self.logger = logging.getLogger("browser_automation")
    
    def load_contexts(self):
        """Load saved context IDs from file"""
        try:
            with open(self.user_contexts_file, 'r') as f:
                saved_contexts = json.load(f)
                # Only load the context IDs, not the full contexts
                for user_id, context_data in saved_contexts.items():
                    if isinstance(context_data, dict) and 'context_id' in context_data:
                        self.user_contexts[user_id] = {'context_id': context_data['context_id']}
            print(f"Loaded {len(self.user_contexts)} saved context IDs")
        except (FileNotFoundError, json.JSONDecodeError):
            print("No saved contexts found or file is corrupted. Starting fresh.")
            self.user_contexts = {}
    
    def save_contexts(self):
        """Save context IDs to file"""
        contexts_to_save = {}
        for user_id, context_data in self.user_contexts.items():
            if 'context_id' in context_data:
                contexts_to_save[user_id] = {'context_id': context_data['context_id']}
        
        with open(self.user_contexts_file, 'w') as f:
            json.dump(contexts_to_save, f, indent=2)
        
        print(f"Saved {len(contexts_to_save)} context IDs")
    
    def create_context(self):
        """Create a new browser context"""
        context = self.bb.contexts.create(project_id=os.environ["BROWSERBASE_PROJECT_ID"])
        return context.id
        
    async def create_context_for_user(self, user_id: str) -> Dict:
        """Create a new browser context for a user.
        
        Args:
            user_id: Unique identifier for the user
            
        Returns:
            Dict: Dictionary containing context_id
        """
        
        context_id = self.create_context()
        
        # Store the context ID for future use
        if user_id not in self.user_contexts:
            self.user_contexts[user_id] = {}
        self.user_contexts[user_id]['context_id'] = context_id
        self.save_contexts()
        
        print(f"Created new session with Context ID: {context_id} for user: {user_id}")
        
        return {"context_id": context_id}
    
    async def get_user_context(self, user_id: str) -> Dict:
        """Get the browser context for a user or create one if it doesn't exist.
        
        Args:
            user_id: Unique identifier for the user
            
        Returns:
            Dict: Dictionary containing context_id
        """
        # Check if user exists and has an active browser context
        if user_id in self.user_contexts and "context_id" in self.user_contexts[user_id]:
            return self.user_contexts[user_id]
        
        # Create a new context for the user
        return await self.create_context_for_user(user_id)
    
    def createBasicStealthSession(self, context_id):
        """Create a stealth browser session with specified context ID"""
        session = self.bb.sessions.create(
            project_id=os.environ["BROWSERBASE_PROJECT_ID"],
            browser_settings={
                "fingerprint": {
                    "browsers": ["chrome", "firefox", "edge", "safari"],
                    "devices": ["mobile", "desktop"],
                    "locales": ["en-US", "en-GB"],
                    "operatingSystems": ["android", "ios", "linux", "macos", "windows"],
                    "screen": {
                        "maxHeight": 1080,
                        "maxWidth": 1920,
                        "minHeight": 1080,
                        "minWidth": 1920,
                    },
                    "viewport": {
                        "width": 1920,
                        "height": 1080,
                    },
                },
                "solveCaptchas": True,
                "context": {
                    "id": context_id,
                    "persist": True
                }            
            },
            proxies=[{
                "type": "browserbase",
                "geolocation": {
                    "city": "New York",
                    "state": "NY",
                    "country": "US"
                }
            }],
        )
        print(f"Session URL: https://browserbase.com/sessions/{session.id}")
        return session
    
    async def get_debug_url(self, session_id: str) -> str:
        """Get the debug URL for a Browserbase session.
        
        Args:
            session_id: The ID of the Browserbase session
            
        Returns:
            str: The debug URL for live viewing
        """
        url = f"https://api.browserbase.com/v1/sessions/{session_id}/debug"
        headers = {"X-BB-API-Key": os.environ["BROWSERBASE_API_KEY"]}
        
        # Use aiohttp or httpx for async requests, but for simplicity using requests here
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Raise exception for error status codes
        
        debug_info = response.json()
        return debug_info.get("debuggerUrl") or debug_info.get("url")
    
    async def cleanup_user_session(self, user_id: str):
        """Clean up browser session for a user.
        
        Args:
            user_id: Unique identifier for the user
        """
        if user_id in self.user_contexts:
            # Keep the context_id for future use but clean up the active session
            context_id = self.user_contexts[user_id].get('context_id')
            self.user_contexts[user_id] = {'context_id': context_id} if context_id else {}
            self.save_contexts()
            print(f"Cleaned up session for user: {user_id}")

    async def get_browser(self, context_id):
        """Get a browser instance for the specified context"""
        print(f"Creating browser with context ID: {context_id}")
        bb_session = self.createBasicStealthSession(context_id)
        debug_url = await self.get_debug_url(bb_session.id)

        browser = Browser(config=BrowserConfig(cdp_url=bb_session.connect_url))
        
        # Try using the custom context implementation, fall back to standard if needed
        try:
            # First attempt with the custom UseBrowserbaseContext
            context = UseBrowserbaseContext(
                browser=browser,
                config=BrowserContextConfig(
                    wait_for_network_idle_page_load_time=10.0,
                    highlight_elements=True,
                    #_force_keep_context_alive=True
                )
            )
        except Exception as e:
            print(f"Error creating custom context: {str(e)}. Falling back to standard context.")
            # Fallback to standard BrowserContext if the custom one fails
            context = BrowserContext(
                browser=browser,
                config=BrowserContextConfig(
                    wait_for_network_idle_page_load_time=10.0,
                    highlight_elements=True,
                    #_force_keep_context_alive=True
                )
            )
        
        return browser, context, bb_session, debug_url
    
    async def release_browser_session(self, session_id):
        """
        Release a Browserbase browser session.
        
        Args:
            session_id (str): The ID of the session to release
            
        Returns:
            bool: True if release was successful, False otherwise
        """
        if not session_id:
            self.logger.warning("Cannot release session: No session ID provided")
            return False
            
        try:
            # Get project ID from environment variables
            project_id = os.environ.get("BROWSERBASE_PROJECT_ID")
            
            if not project_id:
                self.logger.warning("Missing BROWSERBASE_PROJECT_ID environment variable. Cannot release session.")
                return False
                
            # Prepare the request to release the session
            release_url = f"https://api.browserbase.com/v1/sessions/{session_id}"
            payload = {
                "projectId": project_id,
                "status": "REQUEST_RELEASE"
            }
            headers = {
                "X-BB-API-Key": os.environ["BROWSERBASE_API_KEY"],
                "Content-Type": "application/json"
            }
            
            # Make the request to release the session
            self.logger.info(f"Releasing session {session_id}...")
            release_response = requests.post(release_url, json=payload, headers=headers)
            
            if release_response.status_code == 200:
                self.logger.info(f"Session {session_id} released successfully")
                return True
            else:
                self.logger.error(f"Failed to release session {session_id}: {release_response.status_code} - {release_response.text}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error releasing session {session_id}: {str(e)}")
            return False

