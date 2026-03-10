import json
import subprocess

from executors.execute_python import execute_python
from executors.execute_java import execute_java
from executors.execute_c import execute_c


def lambda_handler(event, context):
    print("Lambda handler started")
    print(event)
    language = event.get("language", "python")
    code = event.get("code", "")

    if language == "python":
        print("Calling execute_python")
        extra_libraries_to_be_installed = event.get("extra_libraries", [])
        return execute_python(code, extra_libraries_to_be_installed)
    elif language == "java":
        print("Calling execute_java")
        return execute_java(code)
    elif language == "c":
        print("Calling execute_c")
        return execute_c(code)
    else:
        print(f"Unsupported language: {language}")
        return {"statusCode": 400, "body": json.dumps("Unsupported language")}
