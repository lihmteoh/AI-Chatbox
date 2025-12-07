import numpy as np
from fastembed import TextEmbedding

# Load small, fast local model
model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")

def get_embedding(text: str):
    text = text.replace("\n", " ")
    embedding = list(model.embed([text]))[0]
    return np.array(embedding)

def cosine_similarity(a, b):
    a_norm = np.linalg.norm(a)
    b_norm = np.linalg.norm(b)
    if a_norm == 0 or b_norm == 0:
        return 0.0
    return np.dot(a, b) / (a_norm * b_norm)

def search_chunks(query, chunks, vectors, top_k=3):
    q_vec = get_embedding(query)
    sims = [cosine_similarity(q_vec, vec) for vec in vectors]
    idx = np.argsort(sims)[-top_k:][::-1]
    return [chunks[i] for i in idx]
