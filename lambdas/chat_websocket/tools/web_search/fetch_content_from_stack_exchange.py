from typing import Annotated
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from tools.web_search.utils.stack_exchange_extractor import (
    fetch_questions,
    fetch_similar_questions,
    format_results,
)


@tool
def fetch_content_from_stack_exchange(
    query: Annotated[
        str,
        "The query for which Stack Exchange questions and answers will be fetched. It's best to make the query concise, focusing on keywords or key concepts rather than full sentences. For example, a query like 'null pointer exception' will yield better results than a lengthy query like 'definition and prevention of null pointer exceptions'",
    ],
    num_results: Annotated[int, "Number of results to return"] = 5,
    max_answers: Annotated[int, "Maximum number of answers to return per question"] = 3,
    config: RunnableConfig = None,
) -> str:
    """
    Searches Stack Exchange for questions related to a specific query, retrieving relevant discussions, expert answers, and community-driven solutions. Stack Exchange is a network of Q&A sites where users ask, answer, and vote on questions in fields such as programming, AI, software development, mathematics, and more. This function provides high-quality, real-world knowledge, ideal for AI systems requiring accurate, well-explained insights and problem-solving examples from trusted, collaborative communities across a variety of technical and mathematical disciplines. This can be starting point before delving into code generation. This is also an ideal forum to search for proofs.

    Args:
        query (str): The query for which Stack Exchange questions and answers will be fetched.
        num_results (int, optional): The number of top results to fetch. Default is 5.
        max_answers (int, optional): The maximum number of answers to return per question. Default is 3.

    Returns:
        str: A formatted string containing the questions and their top answers.
    """
    try:
        questions = fetch_questions(query, num_results, max_answers)

        if not questions:
            # If no results, try to fetch similar questions
            questions = fetch_similar_questions(query, num_results, max_answers)

        # If questions are found, format and return them
        if questions:
            return format_results(questions)
        else:
            return "No questions with valid answers found."

    except ValueError as e:
        return str(e)
