from data_classes.plan_execute import PlanExecute

from structured_runnables.prompts.basic_friendly_prompt import basic_friendly_prompt
from structured_runnables.prompts.researcher_prompt import researcher_prompt

from agents.memory_agent import memory_agent
from agents.smart_agent import smart_agent
from agents.info_agent import info_agent


def get_agents(state: PlanExecute):
    agents = [
        memory_agent,
        smart_agent,
        info_agent,
    ]

    return agents


def retry_invoke(func, param):
    max_retries = 2
    for attempt in range(max_retries + 1):
        try:
            return func(param)
        except Exception as e:
            print(f"Error occurred: {str(e)}")
            print(f"Error type: {type(e).__name__}")
            if attempt < max_retries:
                print(f"Attempt {attempt + 1} failed. Retrying...")
            else:
                print(f"All {max_retries + 1} attempts failed.")
                print(f"Final error details: {str(e)}")


def get_agent_specialities(state: PlanExecute):
    agents = get_agents(state)
    return "\n".join(f"{agent.name}: {agent.description}" for agent in agents)


def get_prompt_instructions(state: PlanExecute):
    prompt_mode = basic_friendly_prompt
    if state["perform_comprehensive_web_search"]:
        prompt_mode = researcher_prompt
    return prompt_mode
