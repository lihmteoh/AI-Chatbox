from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pydantic_settings import BaseSettings
from openai import OpenAI
import numpy as np
import os

from config import settings
from embedder import search_chunks

app = FastAPI()

# ---------------------------------------------------
# CORS
# ---------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow frontend (localhost:5500)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------
# Load knowledge base
# ---------------------------------------------------
with open("knowledge_base.txt", "r", encoding="utf-8") as f:
    KNOWLEDGE = f.read()

# ---------------------------------------------------
# Chunking function
# ---------------------------------------------------
def chunk_text(text, max_chars=400):
    chunks = []
    current = ""
    for line in text.split("\n"):
        if len(current) + len(line) < max_chars:
            current += line + "\n"
        else:
            chunks.append(current.strip())
            current = line + "\n"
    if current.strip():
        chunks.append(current.strip())
    return chunks

CHUNKS = chunk_text(KNOWLEDGE)

# ---------------------------------------------------
# Load vectors if available
# ---------------------------------------------------
if os.path.exists("vectors.npy"):
    print("Loading vectors.npy...")
    VECTORS = np.load("vectors.npy", allow_pickle=True)
else:
    print("vectors.npy not found — embeddings not loaded yet.")
    VECTORS = None

# ---------------------------------------------------
# Pydantic models
# ---------------------------------------------------
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

# ---------------------------------------------------
# OpenAI client
# ---------------------------------------------------
client = OpenAI(api_key=settings.OPENAI_API_KEY)

# ---------------------------------------------------
# Health endpoint
# ---------------------------------------------------
@app.get("/health")
def health():
    return {"status": "ok"}

# ---------------------------------------------------
# Chat endpoint (RAG)
# ---------------------------------------------------
@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    # If vectors not loaded, we cannot retrieve context
    if VECTORS is None:
        return ChatResponse(
            reply="⚠️ Embeddings not generated yet. Please run generate_vectors.py first."
        )

    # Retrieve relevant chunks
    relevant_chunks = search_chunks(request.message, CHUNKS, VECTORS, top_k=3)
    CONTEXT = "\n\n".join(relevant_chunks)

    SYSTEM_PROMPT = f"""
You are Agilent AI Support Assistant.

Use the context below to answer user questions. 
If the answer is not in the context, respond: 
"I'm sorry, I do not have enough information."

--- CONTEXT ---
{CONTEXT}
"""

    try:
        completion = client.chat.completions.create(
            model=settings.MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": request.message},
            ]
        )

        answer = completion.choices[0].message.content
        return ChatResponse(reply=answer)

    except Exception as e:
        return ChatResponse(reply=f"⚠️ Error: {str(e)}")
