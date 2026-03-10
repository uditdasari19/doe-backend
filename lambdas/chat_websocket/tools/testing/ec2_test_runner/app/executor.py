import os
import uuid
import logging
import asyncio
import boto3
from typing import Dict
from models import TestExecutionResult
from browser_agent import query_browser
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# S3 client initialization
s3_client = boto3.client('s3')

# Set the S3 bucket name and region
S3_BUCKET_NAME = 'doe-resources'  # Replace with your actual bucket name
S3_REGION = 'us-east-1'  # Replace with your bucket's region


async def upload_to_s3(local_file_path: str, s3_key: str) -> str:
    """Upload a file to S3 and return its downloadable URL."""
    try:
        s3_client.upload_file(local_file_path, S3_BUCKET_NAME, s3_key)
        logger.info(f"Successfully uploaded {local_file_path} to S3 as {s3_key}")
        # Generate the S3 URL
        s3_url = f"https://{S3_BUCKET_NAME}.s3.{S3_REGION}.amazonaws.com/{s3_key}"
        return s3_url
    except Exception as e:
        logger.error(f"Error uploading file to S3: {str(e)}", exc_info=True)
        raise


async def execute_test_step(
    action: str,
    test_number: int
) -> TestExecutionResult:
    """Execute a single test step and handle results."""
    try:
        logger.info(f"Executing action: {action}")
        
        # Simulate browser result - replace with actual browser automation
        result = await query_browser(action)
        result = str(result)
        
        # Generate a unique filename for the test artifact
        unique_file_name = f"{uuid.uuid4()}_testcase_{test_number}.gif"
        
        # Upload test artifact to S3 if available
        source_file = "agent_history.gif"
        if os.path.exists(source_file):
            # Upload to S3 and get the URL
            s3_key = f"test_artifacts/{unique_file_name}"
            downloadable_link = await upload_to_s3(source_file, s3_key)
        else:
            logger.warning(f"Source file '{source_file}' not found")
            downloadable_link = None

        return TestExecutionResult(
            step_action=action,
            execution_succeeded="true",
            error="None",
            agent_history_path=downloadable_link,
            conversation = result
        )
    except Exception as e:
        logger.error(f"Error executing action: {str(e)}", exc_info=True)
        return TestExecutionResult(
            step_action=action,
            execution_succeeded="false",
            error=f"Error: {str(e)}",
            agent_history_path=None,
            conversation=result
        )


async def execute_test_cases(action: str) -> Dict:
    """Execute a single test action and return results."""
    logger.info(f"Processing action: {action}")

    # Execute the action as a single test step
    result = await execute_test_step(action, test_number=1)

    # Return results in the required format
    return result
