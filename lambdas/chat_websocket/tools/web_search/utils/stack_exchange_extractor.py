import requests
from bs4 import BeautifulSoup
from typing import List
from tools.web_search.model.stack_exchange_models import Answer, Question

BASE_URL = "https://api.stackexchange.com/2.3"
SITE = "stackoverflow"

def clean_html(html_content):
    """
    Clean HTML tags from the content using BeautifulSoup.
    """
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        return soup.get_text()
    except Exception as e:
        raise ValueError("Error cleaning HTML content") from e

def send_api_request(url: str, params: dict) -> dict:
    """
    Sends a GET request to the Stack Exchange API with error handling and retries.
    """
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()  # Will raise an HTTPError for bad status codes
        return response.json()
    except requests.exceptions.HTTPError as http_err:
        raise ValueError(f"HTTP error occurred: {str(http_err)}")
    except requests.exceptions.RequestException as req_err:
        raise ValueError(f"Request error occurred: {str(req_err)}")
    except Exception as e:
        raise ValueError(f"An error occurred: {str(e)}")

def fetch_answers(question_id: int, max_answers: int) -> List['Answer']:
    """
    Fetch the top `max_answers` for a given question from the Stack Overflow API.
    """
    answers_url = f"{BASE_URL}/questions/{question_id}/answers"
    answers_params = {
        'site': SITE,
        'filter': 'withbody'  # Include full answer body
    }

    # Get answers for the question
    answers_data = send_api_request(answers_url, answers_params)
    answers = []
    answer_count = 0

    for answer in answers_data.get('items', []):
        if answer['score'] >= 0 and answer_count < max_answers:
            try:
                cleaned_answer = clean_html(answer['body'])
            except Exception:
                cleaned_answer = "[Error cleaning answer body]"
            answers.append(Answer(answer=cleaned_answer, upvotes=answer['score']))
            answer_count += 1
    return answers

def fetch_questions(query: str, num_results: int, max_answers: int) -> List['Question']:
    """
    Fetch questions and their top answers for a given search query from the Stack Exchange API.
    """
    search_url = f"{BASE_URL}/search/advanced"
    search_params = {
        'order': 'desc',
        'sort': 'relevance',
        'q': query,
        'site': SITE
    }

    # Get search results for the query
    search_data = send_api_request(search_url, search_params)
    questions = []

    for item in search_data.get('items', [])[:num_results]:
        question_title = item['title']
        question_link = item['link']
        question_id = item['question_id']

        # Get top answers for the question
        answers = fetch_answers(question_id, max_answers)

        # Only add question if it has answers
        if answers:
            questions.append(Question(title=question_title, link=question_link, answers=answers))
        else:
            # If no answers found, add a fallback message to the question
            questions.append(Question(title=question_title, link=question_link, answers=[Answer(answer="No answers available", upvotes=0)]))

    return questions

def fetch_similar_questions(query: str, num_results: int, max_answers: int) -> List['Question']:
    """
    Fetch similar questions when no results from the search query, using the `/similar` endpoint.
    """
    similar_url = f"{BASE_URL}/similar"
    similar_params = {
        'order': 'desc',
        'sort': 'relevance',
        'title': query,
        'site': SITE,
        'pagesize': num_results
    }

    # Get similar questions
    similar_data = send_api_request(similar_url, similar_params)
    questions = []

    for item in similar_data.get('items', [])[:num_results]:
        question_title = item['title']
        question_link = item['link']
        question_id = item['question_id']

        # Get top answers for the question
        answers = fetch_answers(question_id, max_answers)

        # Only add question if it has answers
        if answers:
            questions.append(Question(title=question_title, link=question_link, answers=answers))
        else:
            # If no answers found, add a fallback message
            questions.append(Question(title=question_title, link=question_link, answers=[Answer(answer="No answers available", upvotes=0)]))

    return questions

def format_results(questions: List['Question']) -> str:
    """
    Format the questions and answers into a readable string.
    """
    formatted_results = []
    for question in questions:
        formatted_results.append({
            "question": question.title,
            "link": question.link,
            "answers": [{"answer": answer.answer, "upvotes": answer.upvotes} for answer in question.answers]
        })
    return str(formatted_results)
