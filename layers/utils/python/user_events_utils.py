import boto3
from datetime import datetime

def upload_user_event(user_id: str, event_type: str, event_details: str, event_timestamp: str):
    """
    Upload user event to DynamoDB table.
    
    Args:
        user_id (str): User ID (partition key)
        event_type (str): Type of event
        event_details (str): Details of the event
        event_timestamp (str, optional): Custom event timestamp. If not provided, current time will be used.
    """
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('global_user_events')
    
    try:
        table.put_item(
            Item={
                'user_id': user_id,  # partition key
                'timestamp': str(datetime.now().isoformat()),  # sort key
                'event_timestamp': event_timestamp,
                'event_type': event_type,
                'event_details': event_details
            }
        )
    except Exception as e:
        print(f"Failed to upload user event to DynamoDB: {str(e)}")
        raise

def delete_user_event(user_id: str, timestamp: str):
    """
    Delete a user event from DynamoDB table given user_id and timestamp.
    
    Args:
        user_id (str): User ID (partition key)
        timestamp (str): Timestamp (sort key)
    """
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('global_user_events')
    
    try:
        table.delete_item(
            Key={
                'user_id': user_id,  # partition key
                'timestamp': timestamp  # sort key
            }
        )
    except Exception as e:
        print(f"Failed to delete user event from DynamoDB: {str(e)}")
        raise

def get_user_events(user_id: str):
    """
    Fetch list of events for a given user_id.
    
    Args:
        user_id (str): User ID to fetch events for
        
    Returns:
        list: List of event dictionaries containing event details
    """
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('global_user_events')
    
    # Build key condition expression
    key_condition = "user_id = :uid"
    expression_values = {':uid': user_id}

    try:
        response = table.query(
            KeyConditionExpression=key_condition,
            ExpressionAttributeValues=expression_values
        )
        
        return response.get('Items', [])
        
    except Exception as e:
        print(f"Failed to fetch user events from DynamoDB: {str(e)}")
        raise