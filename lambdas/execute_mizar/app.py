from executors.execute_mizar import execute_mizar


def lambda_handler(event, context):
    print("Lambda handler started")
    print(event)
    code = event.get("code", "")

    print("Calling execute_mizar with code: ", code)
    return execute_mizar(code)
