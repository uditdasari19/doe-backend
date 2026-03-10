import json
import subprocess

from lambdas.execute_markdown import execute_markdown


def lambda_handler(event, context):
    print("Lambda handler started")
    print(event)
    code = event.get("code", "")

    print("Calling execute_lean with code: ", code)
    return execute_markdown(code)
