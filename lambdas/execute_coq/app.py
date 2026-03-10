import json
import subprocess

from executors.execute_coq import execute_coq


def lambda_handler(event, context):
    print("Lambda handler started")
    print(event)
    code = event.get("code", "")

    print("Calling execute_lean with code: ", code)
    return execute_coq(code)
