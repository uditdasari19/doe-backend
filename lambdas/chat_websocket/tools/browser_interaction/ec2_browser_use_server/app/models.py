from pydantic import BaseModel
from typing import Dict, Optional, List, Any

class ScrapLinksRequest(BaseModel):
    user_id: str
    links: List[str]

class ScrapLinksResponse(BaseModel):
    status: str
    message: str
    s3_locations: List[str]

class RunQueryRequest(BaseModel):
    user_id: str
    query: str
    callback_url: Optional[str] = None  # For webhook callbacks if needed

class UserInputRequest(BaseModel):
    task_id: str
    input_response: str

class TaskStatus(BaseModel):
    task_id: str
    user_id: str
    status: str
    message: Optional[str] = None
    result: Optional[str] = None
    input_required: Optional[bool] = None
    input_question: Optional[str] = None
    session_id: Optional[str] = None