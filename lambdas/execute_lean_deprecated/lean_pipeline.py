import os
import time
import io
import openai
from pinecone import Pinecone
from PyPDF2 import PdfReader
import pytesseract
from PIL import Image
# Initialize Pinecone and the SentenceTransformer model
pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
index_name = 'archival-memory'
index = pc.Index(index_name)
def extract_text_from_pdf(pdf_path):
    """Extract text from PDF including text from images."""
    reader = PdfReader(pdf_path)
    extracted_text = []
    for page in reader.pages:
        if page.extract_text():
            extracted_text.append(page.extract_text())
        # Process images if they exist
        for img in page.images:
            pil_image = Image.open(img)
            text_from_image = pytesseract.image_to_string(pil_image)
            if text_from_image.strip():
                extracted_text.append(text_from_image)
    return " ".join(extracted_text)
def chunk_content(content, chunk_size=300):
    """Split content into manageable chunks for embedding."""
    words = content.split()
    return [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]
def initialize_and_vectorize_pdf(pdf_path, namespace):
    """Initialize the namespace and vectorize PDF content."""
    index_stats = index.describe_index_stats()
    if namespace in index_stats.get("namespaces", {}):
        print(f"Namespace '{namespace}' already exists. Skipping PDF vectorization.")
        return
    print(f"Namespace '{namespace}' not found. Uploading and vectorizing PDF...")
    reader = PdfReader(pdf_path)
    vectors = []
    batch_size = 100
    page_number = 0
    for page in reader.pages:
        page_number += 1
        try:
            # Extract text from the page
            text = page.extract_text()
            if text and text.strip():
                text_vector = get_vector_embeddings(text)
                vectors.append({
                    "id": f"text-page-{page_number}",
                    "values": text_vector,
                    "metadata": {"type": "text", "page_number": page_number, "text": text},
                })
            # Upsert vectors in batches
            if len(vectors) >= batch_size:
                index.upsert(vectors, namespace=namespace)
                print(f"Successfully upserted {len(vectors)} vectors.")
                vectors.clear()
        except Exception as e:
            print(f"Error processing page {page_number}: {e}")
            continue
    # Upsert remaining vectors
    if vectors:
        index.upsert(vectors, namespace=namespace)
        print(f"Successfully upserted remaining {len(vectors)} vectors.")
    print(f"PDF vectorization complete for namespace '{namespace}'.")
def get_vector_embeddings(string: str):
    response = openai.embeddings.create(
        model="text-embedding-3-large",
        input=string
    )
    return response.data[0].embedding
def iterative_tree_search(query, namespace, max_depth=3, top_k=5, max_docs=5):
    """Perform an iterative search over vectorized content with a document limit."""
    if max_depth <= 0 or max_docs <= 0:
        return []
    # Get the vector for the query
    vector = get_vector_embeddings(query)
    # Query the Pinecone index
    try:
        results = index.query(
            vector=vector,
            top_k=top_k,
            namespace=namespace,
            include_metadata=True,
        )
    except Exception as e:
        print(f"Error querying Pinecone: {e}")
        return []
    # Collect retrieved documents
    retrieved_docs = [res["metadata"]["text"] for res in results["matches"]]
    max_docs -= len(retrieved_docs)
    # Recursively search the retrieved documents
    all_docs = []
    for doc in retrieved_docs:
        if max_docs <= 0:
            break
        additional_docs = iterative_tree_search(doc, namespace, max_depth - 1, top_k, max_docs)
        all_docs.extend(additional_docs)
        max_docs -= len(additional_docs)
    # Combine the current retrieved docs with recursive results
    return retrieved_docs + all_docs