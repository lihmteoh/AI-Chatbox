import numpy as np
from embedder import get_embedding
from app import chunk_text, KNOWLEDGE

print("📌 Generating embeddings (FastEmbed local model)...")

# Split knowledge base into chunks
CHUNKS = chunk_text(KNOWLEDGE)

vectors = []
for ch in CHUNKS:
    print(f"Embedding chunk: {ch[:40]}...")
    vec = get_embedding(ch)
    vectors.append(vec)

vectors = np.array(vectors)

# Save vectors for runtime search
np.save("vectors.npy", vectors)

print(f"✅ Saved {len(vectors)} embeddings to vectors.npy")
