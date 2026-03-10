import openai

def get_vector_embeddings(string: str):
    response = openai.embeddings.create(
        model="text-embedding-3-large",
        input=string
    )
    return response.data[0].embedding

