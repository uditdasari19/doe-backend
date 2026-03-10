import uuid
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate

from agents.smart_agent import smart_agent
from agents.info_agent import info_agent
from agents.memory_agent import memory_agent

from data_classes.act import Act
from llm_config import get_llm
from structured_runnables.prompts.spotify_instructions import spotify_instructions
from structured_runnables.prompts.act_prompt import act_prompt

AGENTS = [
    smart_agent,
    info_agent,
    memory_agent,
]

AGENTS_SPECIALITIES = "\n".join(f"{i.name}: {i.description}" for i in AGENTS)

DESCRIPTION = ChatPromptTemplate.from_template(
    """For the given objective, first understand the objective using the context provided below from previous chat messages.

    {prompt_mode}

    If you are not confident about responding correctly, create a step-by-step plan:
    1. Develop a plan with up to 4 steps.
    2. Assign tasks to specific agents based on their specialties.
    3. Ensure each step has complete information for execution.
    4. The final step should yield the correct answer, including:
       - Links for all recommended items
       - Document/code if requested by the user

    Note: Any links to visualizations generated are private and should not be validated by other agents.

    """
    + spotify_instructions
    + """

    Avoid superfluous steps. The agents can only follow your instructions, so provide comprehensive task details.

    The specialities of the agents have been mentioned below.
    Create a plan by assigning tasks to agents according to their speciality.
    Critical: You must provide extremely detailed and comprehensive instructions to each agent, including ALL specific details from the user's query. Agents have NO ACCESS to the original user query, so your task description must be exhaustive and include every relevant piece of information. Failure to include any detail from the user's query may result in incomplete or incorrect responses. Be as thorough and explicit as possible to ensure the agent can answer correctly based solely on your instructions.
    """
    + "{agent_specialities}"
    + """
    "\nRespond with the agent and their detailed task."
    "\nEach agent will perform a task and respond with their results."
    Objective: {objective}

    Context from previous chat messages as a list of Tuples (author, message): {existing_messages}
    The final response for the query above should not contain phrases referring any agents or the plan/plan steps etc.
"""
    + act_prompt
)

llm = get_llm(resource_usage_tracker_id=uuid.uuid4())

planner = llm.with_structured_output(Act)
