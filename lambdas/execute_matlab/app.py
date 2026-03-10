from executors.execute_matlab import execute_matlab


def lambda_handler(event, context):
    print("Lambda handler started")
    print(event)
    code = event.get("code", "")

    print("Calling execute_matlab with code: ", code)
    return execute_matlab(code)
