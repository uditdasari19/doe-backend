import boto3
import os
import asyncio
from typing import Dict

# Setup DynamoDB
def get_dynamodb():
    """Get DynamoDB resource"""
    return boto3.resource(
        'dynamodb',
        region_name=os.environ.get('AWS_REGION', 'us-east-1'),
    )

# Setup DynamoDB table
def setup_dynamodb():
    """Create DynamoDB table if it doesn't exist and enable TTL"""
    dynamodb = get_dynamodb()
    
    # Check if table exists
    existing_tables = [table.name for table in dynamodb.tables.all()]
    table_name = os.environ.get('DYNAMODB_TABLE', 'BrowserAutomationTasks')
    
    if table_name not in existing_tables:
        print(f"Creating DynamoDB table: {table_name}")
        table = dynamodb.create_table(
            TableName=table_name,
            KeySchema=[
                {'AttributeName': 'task_id', 'KeyType': 'HASH'}
            ],
            AttributeDefinitions=[
                {'AttributeName': 'task_id', 'AttributeType': 'S'}
            ],
            ProvisionedThroughput={
                'ReadCapacityUnits': 5,
                'WriteCapacityUnits': 5
            }
        )
        table.meta.client.get_waiter('table_exists').wait(TableName=table_name)
        print(f"Table created: {table_name}")
        
        # Enable TTL on the table after creation
        dynamodb_client = boto3.client('dynamodb')
        dynamodb_client.update_time_to_live(
            TableName=table_name,
            TimeToLiveSpecification={
                'Enabled': True,
                'AttributeName': 'ttl'
            }
        )
        print(f"TTL enabled on table: {table_name}")
    else:
        # Table already exists, make sure TTL is enabled
        try:
            dynamodb_client = boto3.client('dynamodb')
            ttl_status = dynamodb_client.describe_time_to_live(TableName=table_name)
            
            # If TTL is not enabled, enable it
            if ttl_status.get('TimeToLiveDescription', {}).get('TimeToLiveStatus') != 'ENABLED':
                dynamodb_client.update_time_to_live(
                    TableName=table_name,
                    TimeToLiveSpecification={
                        'Enabled': True,
                        'AttributeName': 'ttl'
                    }
                )
                print(f"TTL enabled on existing table: {table_name}")
        except Exception as e:
            print(f"Warning: Could not verify TTL status: {str(e)}")
    
    return dynamodb.Table(table_name)

# Global reference to the tasks table
tasks_table = None

def get_table():
    """Get the DynamoDB table, initializing it if necessary"""
    global tasks_table
    if tasks_table is None:
        tasks_table = setup_dynamodb()
    return tasks_table