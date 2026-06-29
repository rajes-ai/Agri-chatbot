import json
import numpy as np
import faiss
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# -------------------------
# Load chunks
# -------------------------
def load_chunks(path="data/json/acres_chunks.json"):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

# -------------------------
# Embeddings
# -------------------------
def embed_texts(texts):
    res = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts
    )
    return np.array([r.embedding for r in res.data]).astype("float32")

# -------------------------
# Build FAISS index
# -------------------------
def build_index(chunks):
    texts = [c["text"] for c in chunks]
    vectors = embed_texts(texts)

    dim = vectors.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(vectors)

    return index

# -------------------------
# Search
# -------------------------
def search(query, index, chunks, k=5):
    q_vec = embed_texts([query])
    distances, indices = index.search(q_vec, k)

    return [chunks[i] for i in indices[0]]

# -------------------------
# Main
# -------------------------
if __name__ == "__main__":
    chunks = load_chunks()

    index = build_index(chunks)

    faiss.write_index(index, "data/faiss.index")
    print(f"FAISS built with {len(chunks)} chunks")
    print("Saved FAISS index → data/faiss.index")

    query = "What is ACRES payment limit?"
    results = search(query, index, chunks)

    print("\nTOP RESULTS:\n")

    for r in results:
        print("-----")
        print(r["text"])
        print(r["metadata"])