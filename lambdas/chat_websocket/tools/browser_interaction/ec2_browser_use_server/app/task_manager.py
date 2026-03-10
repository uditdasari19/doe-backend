import asyncio
from typing import Dict
import os
from langchain_openai import ChatOpenAI
from db_operations import update_task_status
from controller import controller
from browser_manager import BrowserContextManager

# Store active tasks
active_tasks = {}



# Task execution
async def execute_browser_task(task_id: str, user_id: str, query: str, context_manager: BrowserContextManager):
    """Execute a browser automation task"""
    # Set task name for context
    asyncio.current_task().set_name(task_id)
    
    # Store task context
    active_tasks[task_id] = {
        'user_id': user_id,
        'query': query
    }
    
    try:
        # Update task status
        await update_task_status(
            task_id=task_id,
            status="PROCESSING",
            message="Setting up browser session"
        )
        
        # Get or create user context
        user_context = await context_manager.get_user_context(user_id)
        
        # Get browser and context
        browser, context, session, debug_url = await context_manager.get_browser(user_context['context_id'])
        
        # Store session ID in active_tasks and in DynamoDB
        active_tasks[task_id]['session_id'] = session.id
        
        # Update status with session ID
        await update_task_status(
            task_id=task_id,
            status="PROCESSING",
            message=f"Browser session ready. Session ID: {session.id}",
            session_id=session.id
        )
        
        # Import Agent
        from browser_use import Agent
        
        # Create and run the agent
        agent = Agent(
            task=query, 
            llm=ChatOpenAI(model="gpt-4o"), 
            browser=browser, 
            browser_context=context,
            controller=controller
        )
        
        # Run the agent
        result = await agent.run()
        await context_manager.release_browser_session(session.id)
        
        # Update task status
        await update_task_status(
            task_id=task_id,
            status="COMPLETED",
            message="Task completed successfully",
            result=str(result)
        )
        
    except Exception as e:
        # Update task status with error
        await update_task_status(
            task_id=task_id,
            status="FAILED",
            message=f"Error: {str(e)}"
        )
    
    finally:
        # Clean up
        if task_id in active_tasks:
            del active_tasks[task_id]