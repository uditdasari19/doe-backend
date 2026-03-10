from dataclasses import dataclass
from typing import List

@dataclass
class Answer:
    """
    Data class representing an answer with its content and upvotes.
    """
    answer: str
    upvotes: int

@dataclass
class Question:
    """
    Data class representing a question, including its title, link, and answers.
    """
    title: str
    link: str  # Include the link to the question
    answers: List[Answer]
