from typing import Annotated
from langchain_community.document_loaders import WebBaseLoader
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig 


@tool
def fetch_context_from_article(
    url: Annotated[
        str, "The URL of the article from which the text needs to be fetched."
    ],
    config: RunnableConfig = None,
) -> str:
    """
    Fetches and returns the text content from the specified article URL.
    """

    print("Received fetch_article_text query with url: ", url)
    # Initialize the WebBaseLoader with the article URL
    loader = WebBaseLoader(url)

    # Load the document from the URL
    documents = loader.load()

    # Extract text from the list of documents
    article_text = ""
    for doc in documents:
        article_text += doc.page_content

    return article_text
