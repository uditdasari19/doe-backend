import openai

def get_text_from_vector_embeddings(vector_embeddings: list):
    response = openai.embeddings.create(
        model="text-embedding-3-large",
        input=vector_embeddings
    )
    return response.data[0].embedding

