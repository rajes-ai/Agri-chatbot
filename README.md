# 🌾 Agri Chatbot – ACRES RAG Assistant

An AI-powered chatbot that answers questions about Irish agricultural schemes using **Retrieval-Augmented Generation (RAG)**.

The application scrapes information from **gov.ie**, extracts structured content, creates embeddings with the OpenAI Embeddings API, stores them in a FAISS vector database, and provides conversational answers through a Streamlit web interface.

---

## Features

* Scrapes scheme information from gov.ie
* Extracts clean sections from HTML pages
* Chunks documents for semantic search
* Generates OpenAI embeddings
* Stores vectors in a FAISS index
* Retrieves relevant context using vector similarity search
* Answers user questions using Retrieval-Augmented Generation (RAG)
* Modern Streamlit chat interface
* Download complete conversation
* Share conversation via WhatsApp

---

## Project Structure

```text
agri_chatbot/
│
├── data/
│   ├── json/
│   │   ├── acres.json
│   │   └── acres_chunks.json
│   ├── faiss.index
│   └── metadata.json
│
├── scraper/
│   └── scraper.py
│
├── rag/
│   ├── chunker.py
│   ├── vectorstore.py
│   └── qa_engine.py
│
├── streamlit_app.py
├── requirements.txt
├── .env
└── README.md
```

---

## Technology Stack

* Python 3.11+
* Streamlit
* BeautifulSoup4
* Requests
* OpenAI Python SDK
* FAISS
* NumPy
* python-dotenv

---

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd agri_chatbot
```

### 2. Create a virtual environment

macOS/Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## Configure OpenAI

Create a `.env` file in the project root.

```env
OPENAI_API_KEY=your_openai_api_key
```

---

## Step 1 – Scrape Data

Run the scraper to extract scheme information.

```bash
python scraper/scraper.py
```

Output:

```
data/json/acres.json
```

---

## Step 2 – Create Chunks

Split the extracted document into semantic chunks.

```bash
python rag/chunker.py
```

Output:

```
data/json/acres_chunks.json
```

---

## Step 3 – Build Vector Store

Generate embeddings and build the FAISS vector index.

```bash
python rag/vectorstore.py
```

Output:

```
data/faiss.index
data/metadata.json
```

---

## Step 4 – Run the Chatbot

```bash
streamlit run streamlit_app.py
```

The application will be available at:

```
http://localhost:8501
```

---

## Data Pipeline

```text
gov.ie
   │
   ▼
Web Scraper
   │
   ▼
JSON Document
   │
   ▼
Chunker
   │
   ▼
OpenAI Embeddings
   │
   ▼
FAISS Vector Store
   │
   ▼
Retriever
   │
   ▼
GPT Response
   │
   ▼
Streamlit Chatbot
```

---

## Example Questions

* What is ACRES?
* What are the payment limits under ACRES?
* What is the difference between ACRES General and Co-operation?
* Who is eligible for ACRES?
* What are the rates of payment?
* What is the Commonage Score Review process?
* What is the AgriSnap app?

---

## Current Dataset

The chatbot currently includes:

* Agri-Climate Rural Environment Scheme (ACRES)

The architecture supports adding additional schemes in the future by scraping more pages and rebuilding the vector index.

---

## Future Enhancements

* Support multiple agricultural schemes
* Hybrid search (BM25 + Vector Search)
* Conversation memory
* Source citations with clickable links
* PDF conversation export
* User authentication
* Feedback and analytics dashboard
* Docker deployment
* Cloud deployment (AWS, Azure, or Render)

---

## License

This project is intended for educational and demonstration purposes.

Data is sourced from the Irish Government's public **gov.ie** website.

---

## Author

Developed as a Retrieval-Augmented Generation (RAG) chatbot for Irish agricultural scheme information using OpenAI, FAISS, and Streamlit.
