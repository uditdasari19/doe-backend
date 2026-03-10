import json
import subprocess

from executors.execute_mermaid import execute_mermaid


def lambda_handler(event, context):
    print("Lambda handler started")
    print(event)
    code = event.get("code", "")

    print("Calling execute_lean with code: ", code)
    return execute_mermaid(code)
