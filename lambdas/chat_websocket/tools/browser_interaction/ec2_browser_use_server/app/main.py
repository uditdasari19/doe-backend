from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse
import uvicorn
import asyncio
import os
from dotenv import load_dotenv

# Import local modules
from models import RunQueryRequest, UserInputRequest, TaskStatus, ScrapLinksRequest, ScrapLinksResponse
from task_manager import execute_browser_task
from db_manager import setup_dynamodb
from db_operations import get_task_record, update_task_status
from browser_manager import BrowserContextManager
from scraper import scrape_links

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(title="Browser Automation API")

# Initialize context manager
context_manager = BrowserContextManager()

# Initialize DynamoDB table
tasks_table = None

@app.on_event("startup")
async def startup_event():
    """Initialize resources when the server starts"""
    global tasks_table
    tasks_table = setup_dynamodb()

@app.post("/run_query", response_model=TaskStatus)
async def run_query(request: RunQueryRequest, background_tasks: BackgroundTasks):
    """Run a browser automation query"""
    # Generate a unique task ID
    import uuid
    task_id = str(uuid.uuid4())
    
    # Create initial task record in the database
    from db_operations import create_task_record
    await create_task_record(task_id, request.user_id, "PENDING", request.query)
    
    # Run the task in the background
    background_tasks.add_task(execute_browser_task, task_id, request.user_id, request.query, context_manager)
    
    # Return the task ID immediately
    return TaskStatus(
        task_id=task_id,
        user_id=request.user_id,
        status="PENDING",
        message="Task started"
    )

@app.get("/task_status/{task_id}", response_model=TaskStatus)
async def get_task_status(task_id: str):
    """Get the status of a task"""
    task_record = await get_task_record(task_id)
    if not task_record:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return TaskStatus(
        task_id=task_id,
        user_id=task_record.get('user_id', ''),
        status=task_record.get('status', 'UNKNOWN'),
        message=task_record.get('message', ''),
        result=task_record.get('result'),
        input_required=task_record.get('input_required', False),
        input_question=task_record.get('input_question'),
        session_id=task_record.get('session_id')
    )

@app.post("/provide_input", response_model=TaskStatus)
async def provide_input(request: UserInputRequest):
    """Provide input for a task that requires human interaction"""
    task_record = await get_task_record(request.task_id)
    if not task_record:
        raise HTTPException(status_code=404, detail="Task not found")
    
    current_status = task_record.get('status')
    
    # Check if task is waiting for input or action
    if current_status not in ["INPUT_REQUIRED", "ACTION_REQUIRED"]:
        raise HTTPException(status_code=400, detail=f"Task is not waiting for input or action (current status: {current_status})")
    
    # Determine the new status based on the current status
    new_status = "INPUT_PROVIDED" if current_status == "INPUT_REQUIRED" else "ACTION_COMPLETED"
    
    # Update the task record with the provided input
    await update_task_status(
        task_id=request.task_id,
        status=new_status,
        input_response=request.input_response
    )
    
    return TaskStatus(
        task_id=request.task_id,
        user_id=task_record.get('user_id', ''),
        status=new_status,
        message="Input provided successfully" if new_status == "INPUT_PROVIDED" else "Action completed successfully",
        session_id=task_record.get('session_id')
    )

# Scrape links endpoint
@app.post("/scrape_links", response_model=ScrapLinksResponse)
async def scrape_links_endpoint(request: ScrapLinksRequest):
    """
    Scrape content from a list of URLs and upload to S3
    Returns the S3 locations of the uploaded content
    """
    return await scrape_links(request, context_manager)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)