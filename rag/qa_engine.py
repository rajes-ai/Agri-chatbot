import os
from openai import OpenAI
import numpy as np
import faiss
import json
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# load data
def load_chunks():
    with open("data/json/acres_chunks.json", "r", encoding="utf-8") as f:
        return json.load(f)

chunks = load_chunks()

# load FAISS index
index = faiss.read_index("data/faiss.index")

# embed query
def embed(text):
    res = client.embeddings.create(
        model="text-embedding-3-small",
        input=[text]
    )
    return np.array(res.data[0].embedding, dtype="float32")

def retrieve(query, k=4):
    q_emb = embed(query).reshape(1, -1)
    scores, idxs = index.search(q_emb, k)

    results = []
    for i in idxs[0]:
        if i < len(chunks):
            results.append(chunks[i])
    return results

def build_context(results):
    return "\n\n".join([r["text"] for r in results])

def ask_llm(query):
    docs = retrieve(query)
    context = build_context(docs)

    prompt = f"""
You are an expert assistant on Irish Agriculture Schemes (ACRES).

Use ONLY the context below to answer.

Context:
{context}

Question:
{query}

Answer clearly and concisely for farmers in Ireland.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    while True:
        q = input("\nAsk ACRES chatbot: ")
        print("\n" + ask_llm(q))