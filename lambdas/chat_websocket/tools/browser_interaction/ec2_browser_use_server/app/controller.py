import asyncio
from browser_use import Controller, ActionResult
from db_operations import update_task_status, get_task_record
import os
from browser_manager import BrowserContextManager

context_manager = BrowserContextManager()

# Custom controller with DynamoDB interrupt
controller = Controller()

@controller.action('''
Request user interaction for authentication, verification, selection tasks, and security challenges:

1. AUTHENTICATION & LOGIN:
   - When encountering any login forms or authentication screens
   - For all Google, Microsoft, social media, or service-specific sign-ins
   - When entering email addresses, usernames, passwords, or 2FA/MFA codes
   - Never assume test credentials or bypass authentication flows
   - Do not use random or example login information (such as example@example.com)
   
2. FORM SELECTIONS & CHOICES:
   - For any dropdown menus (country, language, currency, category, etc.)
   - When selecting from multiple options (plans, packages, preferences)
   - For date pickers, time slots, or calendar selections
   - When making purchasing decisions or confirming choices
   
3. SECURITY VERIFICATIONS:
   - For CAPTCHA, reCAPTCHA, or hCaptcha challenges
   - When solving image verification puzzles or text challenges
   - During phone/SMS verification steps
   - For email verification code entry
   
4. PERSONAL INFORMATION:
   - When entering any PII (name, address, phone, etc.)
   - For payment information or financial details
   - When making account security choices
   
5. CONTEXTUAL DECISIONS:
   - When encountering unexpected popups or consent dialogs
   - For cookie consent or privacy preference selections
   - When navigation choices would significantly alter the workflow
   - When faced with terms of service agreements
   
Always provide clear context in your question to the user, including the exact field/action 
requiring input and why it's needed. Include any relevant options or constraints.
''')
async def ask_human_via_dynamodb(question: str) -> str:
    """Request human input via DynamoDB interrupt system"""
    # Get current task context
    current_task_id = asyncio.current_task().get_name()
    
    # Get task details from DynamoDB to make sure we have the latest data
    task_record = await get_task_record(current_task_id)
    
    # Get session ID from DynamoDB record
    session_id = task_record.get('session_id', 'unknown_session')
    
    # Dynamically fetch the debug URL for the session
    try:
        debug_url = await context_manager.get_debug_url(session_id)
    except Exception as e:
        debug_url = "Unable to generate debug URL"
        print(f"Error generating debug URL: {str(e)}")
    
    # Construct a message asking the user to complete the task manually
    user_message = f"ACTION REQUIRED: Please complete the following task manually in the browser session.\n\n"
    user_message += f"Browser URL: {debug_url}\n"
    user_message += f"Session ID: {session_id}\n\n"
    user_message += f"Task: {question}\n\n"
    user_message += f"Type 'done' when you have completed the task."
    
    # Update DynamoDB record to request user action
    await update_task_status(
        task_id=current_task_id,
        status="ACTION_REQUIRED",
        message=user_message,
        input_required=True,
        input_question=user_message
    )
    
    # Wait for user to confirm completion
    while True:
        # Check if input has been provided
        task_record = await get_task_record(current_task_id)
        if task_record.get('status') == "ACTION_COMPLETED":
            # User has confirmed completion, can continue processing
            
            # Update task status to continue processing
            await update_task_status(
                task_id=current_task_id,
                status="PROCESSING",
                input_required=False
            )
            
            # We're not actually using the user's response text, just acknowledging completion
            return ActionResult(extracted_content="done")
        
        # Wait before checking again
        await asyncio.sleep(1)