import streamlit as st
import json
import numpy as np
import faiss
import os
from openai import OpenAI
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ----------------------------
# Load data
# ----------------------------
@st.cache_resource
def load_chunks():
    with open("data/json/acres_chunks.json", "r", encoding="utf-8") as f:
        return json.load(f)

@st.cache_resource
def load_index():
    return faiss.read_index("data/faiss.index")

chunks = load_chunks()
index = load_index()

# ----------------------------
# Embedding
# ----------------------------
def embed(text):
    res = client.embeddings.create(
        model="text-embedding-3-small",
        input=[text]
    )
    return np.array(res.data[0].embedding, dtype="float32")

# ----------------------------
# Retrieve
# ----------------------------
def retrieve(query, k=4):
    q = embed(query).reshape(1, -1)
    scores, idxs = index.search(q, k)

    results = []
    for i in idxs[0]:
        results.append(chunks[i])

    return results

# ----------------------------
# GPT Answer
# ----------------------------
def ask_llm(query, history):
    docs = retrieve(query)
    context = "\n\n".join([d["text"] for d in docs])

    messages = [
        {
            "role": "system",
            "content": "You are an expert assistant on Irish agriculture schemes (ACRES). Use only provided context."
        }
    ]

    # add chat history
    for h in history:
        messages.append(h)

    messages.append({
        "role": "user",
        "content": f"""
Context:
{context}

Question:
{query}
"""
    })

    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages
    )

    return res.choices[0].message.content, docs

# ----------------------------
# Export chat
# ----------------------------
def export_chat(chat_history):
    text = ""
    for msg in chat_history:
        role = msg["role"]
        content = msg["content"]
        text += f"{role.upper()}:\n{content}\n\n"
    return text

def whatsapp_link(text):
    import urllib.parse
    encoded = urllib.parse.quote(text)
    return f"https://wa.me/?text={encoded}"

# ----------------------------
# UI
# ----------------------------
st.set_page_config(page_title="ACRES RAG Chatbot", layout="wide")

st.title("🌾 Ireland Agriculture Schemes - ACRES Chatbot")

if "chat" not in st.session_state:
    st.session_state.chat = []

query = st.chat_input("Ask about ACRES schemes...")

if query:

    st.session_state.chat.append({"role": "user", "content": query})

    with st.spinner("Thinking..."):
        answer, sources = ask_llm(query, st.session_state.chat)

    st.session_state.chat.append({"role": "assistant", "content": answer})

    st.subheader("Answer")
    st.write(answer)

    with st.expander("📚 Sources used"):
        for s in sources:
            st.write(s["text"][:500])
            st.caption(s["metadata"])

# ----------------------------
# Chat display
# ----------------------------
for msg in st.session_state.chat:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# ----------------------------
# Export + Share
# ----------------------------
st.sidebar.header("📤 Export & Share")

if st.sidebar.button("Download Chat (TXT)"):
    chat_text = export_chat(st.session_state.chat)
    st.sidebar.download_button(
        "Download",
        chat_text,
        file_name=f"acres_chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    )

if st.sidebar.button("Generate WhatsApp Share Link"):
    chat_text = export_chat(st.session_state.chat)
    link = whatsapp_link(chat_text[:3000])  # WhatsApp limit safety

    st.sidebar.markdown("### Share Link")
    st.sidebar.write(link)