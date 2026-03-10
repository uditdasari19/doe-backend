from data_classes.plan_execute import PlanExecute

print("imported plan execute")
from nodes.utils import retry_invoke

print("imported utils")
from structured_runnables.reflection import DESCRIPTION, reflection

print("imported reflection")
from structured_runnables.utils.reflection_utils import get_reflection_evaluation

print("imported reflection utils")
ERROR_MESSAGE = "Sorry, I can't find the answer to your query. Please try to rephrase your question."


def reflection_step(state: PlanExecute):
    reflection_chain = DESCRIPTION | reflection
    reflection_iterations_pending = state["reflection_iterations_pending"]
    if reflection_iterations_pending == 0:
        return {
            "response": state["response"],
            "url_to_stream_spotify_audio_on_user_device": state[
                "url_to_stream_spotify_audio_on_user_device"
            ],
        }
    analysis_context = get_reflection_evaluation(
        state["input"], state["past_steps"], state["response"]
    )

    invoke_param = {
        "input": state["input"],
        "past_steps": state["past_steps"],
        "response": state["response"],
        "analysis_context": analysis_context,
    }

    output = retry_invoke(reflection_chain.invoke, invoke_param)

    if output.regenerate_response:
        return {
            "response": None,
            "regenerate_response_instructions": output.regenerate_response_instructions,
            "url_to_stream_spotify_audio_on_user_device": None,
            "reflection_iterations_pending": reflection_iterations_pending - 1,
        }
    else:
        return {
            "response": state["response"],
            "url_to_stream_spotify_audio_on_user_device": state[
                "url_to_stream_spotify_audio_on_user_device"
            ],
            "reflection_iterations_pending": reflection_iterations_pending - 1,
        }
