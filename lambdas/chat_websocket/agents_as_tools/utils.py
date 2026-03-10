def get_shared_state_context(shared_state):
    shared_state_context = ""
    for key, value in shared_state.items():
        shared_state_context += "The value of " + key + " is " + str(value) + "\n"

    shared_state_context = shared_state_context.replace("{", "<")
    shared_state_context = shared_state_context.replace("}", ">")
    return shared_state_context
