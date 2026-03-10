from data_classes.plan_execute import PlanExecute
from data_classes.response import Response
from data_classes.plan import Plan
print("imported plan")
from nodes.utils import get_agent_specialities, get_prompt_instructions, retry_invoke
print("imported utils")
from structured_runnables.planner import planner, DESCRIPTION
print("imported planner")
ERROR_MESSAGE = "Sorry, I can't find the answer to your query. Please try to rephrase your question."


def plan_step(state: PlanExecute):
    prompt_mode = get_prompt_instructions(state)
    plan_chain = DESCRIPTION | planner

    invoke_param = {
        "objective": state["input"],
        "existing_messages": state["existing_messages"],
        "agent_specialities": get_agent_specialities(state),
        "prompt_mode": prompt_mode,
    }

    output = retry_invoke(plan_chain.invoke, invoke_param).action

    if hasattr(output, 'thought_process') and output.thought_process:
        print("thought process from planner: ", output.thought_process)
    else:
        print("no thought process from planner")

    if isinstance(output, Response):
        print("output from planner: ", output)
        return {
            "response": output.response,
            "url_to_stream_spotify_audio_on_user_device": output.url_to_stream_spotify_audio_on_user_device,
        }
    
    print("\n\n-------------------------------------------------------------------------------------")
    print("Current Plan of Action: \n\n")
    for step in output.steps:
        print("Agent Name: " + step.agent_name)
        print("Agent Task: " + step.agent_task + "\n\n")
    print("-------------------------------------------------------------------------------------")
    if isinstance(output, Plan) and len(output.steps) == 0:
        return {"response": ERROR_MESSAGE}
    else:
        return {"plan": output}
