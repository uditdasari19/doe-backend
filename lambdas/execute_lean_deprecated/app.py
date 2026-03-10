import json
import subprocess

from executors.execute_lean_with_docs import execute_lean_with_docs



def lambda_handler(event, context):
    print("Lambda handler started")
    print(event)
    code = event.get("code", "")

    print("Calling execute_lean with code: ", code)
    return execute_lean_with_docs(code, pdf_path="/var/task/lean_manual.pdf")
