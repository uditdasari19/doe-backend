from data_classes.plan import Plan
from data_classes.plan_execute import PlanExecute
from data_classes.response import Response

from structured_runnables.replanner import replanner, DESCRIPTION

from nodes.utils import get_agent_specialities, get_prompt_instructions, retry_invoke

ERROR_MESSAGE = "Sorry, I can't find the answer to your query. Please try to rephrase your question."


def replan_step(state: PlanExecute):
    prompt_mode = get_prompt_instructions(state)
    replan_chain = DESCRIPTION | replanner
    output = retry_invoke(
        replan_chain.invoke,
        {
            **state,
            "agent_specialities": get_agent_specialities(state),
            "prompt_mode": prompt_mode,
        },
    ).action
    if isinstance(output, Response):
        return {
            "response": output.response,
            "url_to_stream_spotify_audio_on_user_device": output.url_to_stream_spotify_audio_on_user_device,
        }
    elif isinstance(output, Plan) and len(output.steps) == 0:
        return {"response": ERROR_MESSAGE}
    else:
        return {"plan": output}
