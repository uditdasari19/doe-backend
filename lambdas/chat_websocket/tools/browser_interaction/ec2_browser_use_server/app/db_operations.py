import asyncio
from typing import Dict
from db_manager import get_table

async def create_task_record(task_id: str, user_id: str, status: str, query: str):
    """Create a new task record in DynamoDB"""
    # Get current time
    current_time = int(asyncio.get_event_loop().time())
    
    # Calculate TTL (1 week from now)
    one_week_seconds = 7 * 24 * 60 * 60  # 7 days * 24 hours * 60 minutes * 60 seconds
    ttl_timestamp = current_time + one_week_seconds
    
    tasks_table = get_table()
    tasks_table.put_item(
        Item={
            'task_id': task_id,
            'user_id': user_id,
            'status': status,
            'query': query,
            'timestamp': current_time,
            'ttl': ttl_timestamp  # Add TTL attribute
        }
    )

async def update_task_status(task_id: str, status: str, message: str = None, result: Dict = None, 
                             input_required: bool = None, input_question: str = None, 
                             input_response: str = None, session_id: str = None):
    """Update a task record in DynamoDB"""
    update_expression = "SET #status = :status"
    expression_attribute_names = {"#status": "status"}
    expression_attribute_values = {":status": status}
    
    if message is not None:
        update_expression += ", #message = :message"
        expression_attribute_names["#message"] = "message"
        expression_attribute_values[":message"] = message
    
    if result is not None:
        update_expression += ", #result = :result"
        expression_attribute_names["#result"] = "result"
        expression_attribute_values[":result"] = result
    
    if input_required is not None:
        update_expression += ", #input_required = :input_required"
        expression_attribute_names["#input_required"] = "input_required"
        expression_attribute_values[":input_required"] = input_required
    
    if input_question is not None:
        update_expression += ", #input_question = :input_question"
        expression_attribute_names["#input_question"] = "input_question"
        expression_attribute_values[":input_question"] = input_question
    
    if input_response is not None:
        update_expression += ", #input_response = :input_response"
        expression_attribute_names["#input_response"] = "input_response"
        expression_attribute_values[":input_response"] = input_response
    
    if session_id is not None:
        update_expression += ", #session_id = :session_id"
        expression_attribute_names["#session_id"] = "session_id"
        expression_attribute_values[":session_id"] = session_id
    
    update_expression += ", #updated_at = :updated_at"
    expression_attribute_names["#updated_at"] = "updated_at"
    expression_attribute_values[":updated_at"] = int(asyncio.get_event_loop().time())
    
    tasks_table = get_table()
    tasks_table.update_item(
        Key={'task_id': task_id},
        UpdateExpression=update_expression,
        ExpressionAttributeNames=expression_attribute_names,
        ExpressionAttributeValues=expression_attribute_values
    )

async def get_task_record(task_id: str) -> Dict:
    """Get a task record from DynamoDB"""
    tasks_table = get_table()
    response = tasks_table.get_item(Key={'task_id': task_id})
    return response.get('Item', {})