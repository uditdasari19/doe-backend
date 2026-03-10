import json
import subprocess

from lambdas.execute_sql import execute_sql


def lambda_handler(event, context):
    print("Lambda handler started")
    print(event)
    code = event.get("code", "")

    print("Calling execute_lean with code: ", code)
    return execute_sql(code)
