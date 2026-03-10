print("came to 1st line")
from data_classes.plan_execute import PlanExecute
from structured_runnables.utils.brief_summary_creator import create_brief_summary

print("came to 2nd line")
from nodes.utils import get_agents

print("came to 3rd line")


def execute_step(state: PlanExecute):
    """Execute step node, redirects the task to the agent and returns agent response

    Args:
        state (PlanExecute): State of the graph at that point of time

    Returns:
        past_steps: Adds a step in the past_steps in the graph state
    """
    plan_step = state["plan"].steps[0]
    agent_task = plan_step.agent_task
    if state["past_steps"] is not None and len(state["past_steps"]) > 0:
        past_step = state["past_steps"][-1]
        past_step_summary = create_brief_summary(past_step)
        agent_task = (
            plan_step.agent_task
            + "\n\n Here is the summary of the previous step, use it if you have to: "
            + str(past_step_summary)
        )
    agent_task = (
        plan_step.agent_task
        + "\n\n Here is the user_id for the current user, use it if you have to: "
        + state["user_id"]
        + "\n\n Here is the session_id for the current user, use it if you have to: "
        + state["session_id"]
        + "\n\n Here is the chat_id for the current chat, use it if you have to: "
        + state["chat_id"]
        + "\n\n Here is the current date and time right now in ISO 8601 format:  "
        + state["current_date_time_iso"]
        + "\n\n Here is the user's original query, use it to extract more details if needed: "
        + state["input"]
        + "\n\n Here is the latitude and longitude of the user, use it if you have to: "
        + str(state["latitude"])
        + ", "
        + str(state["longitude"])
    )

    AGENTS = get_agents(state)
    response = "Agent name not found, ensure it's one of " + ", ".join(
        i.name for i in AGENTS
    )

    agent_name = plan_step.agent_name
    for agent in AGENTS:
        if agent_name == agent.name:
            print(
                "\n\n-------------------------------------------------------------------------------------"
            )
            print("Executing agent: " + agent_name + " with task: " + agent_task)
            print(
                "-------------------------------------------------------------------------------------"
            )
            response = agent.agent_executor.invoke({"messages": [agent_task]})["output"]
            print("agent_name: " + agent_name + " agent response: " + str(response))

    return {"past_steps": [(plan_step, response)]}
