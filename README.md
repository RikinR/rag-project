# CompanyBrain — HR policy RAG chatbot

A small **Retrieval-Augmented Generation (RAG)** demo: employees ask questions in natural language, the system retrieves the most relevant passages from an HR policy PDF, and a **Large Language Model (LLM)** answers **only from that retrieved text** (grounding). The UI is a Flask-served chat page with a dark theme.

If you have never heard of RAG, start with [What is RAG?](#what-is-rag-retrieval-augmented-generation) below, then follow [How to run](#how-to-run).

---

## What is RAG (Retrieval-Augmented Generation)?

**Problem:** If you paste an entire 40-page employee handbook into an LLM prompt, you hit context limits, pay for tokens you do not need, and dilute attention across irrelevant pages.

**Idea:** Split the document into **chunks** (short sections of text). Turn each chunk into a **vector** (a list of numbers) using an **embedding model**. Vectors that are “close” in space represent text with similar meaning. For each user question, embed the question the same way, find the **nearest** chunk vectors (**semantic search**), and paste **only those chunks** into the LLM prompt as **context**. The model then **generates** an answer conditioned on that context.

**Why it helps:** Answers stay tied to *your* policy wording, you control what the model sees, and you can cite which sections were used.

**What this project does not do:** There is no managed vector database (Pinecone, Weaviate, etc.), no continuous sync with a CMS, and no authentication. It is a **local, educational** layout suitable for learning and small demos.

---

## Architecture (how the pieces fit)

| Step | What happens |
|------|----------------|
| 1. Ingest | `chunking.py` reads a PDF, cleans text, splits it into overlapping-ish chunks, and writes structured JSON (`hr_policy_chunks.json` by default). |
| 2. Index | `vector_embedding.py` embeds every chunk with [Sentence-Transformers](https://www.sbert.net/) and saves vectors + metadata in a single `embedding.joblib` file. |
| 3. Retrieve | `retrieve.py` embeds the user query, scores every stored chunk with **cosine similarity**, returns the top **k** chunks (`RAG_TOP_K` in `.env`). |
| 4. Generate | `response_LLM.py` builds a prompt from those chunks and calls **Groq** (OpenAI-compatible API) with a constrained system-style prompt so answers stay policy-grounded. |
| 5. Serve | `main.py` is a Flask app: static UI, JSON API for chat, in-memory conversation history. |

```
User question
    → embed query (same model as index)
    → cosine similarity vs all chunk embeddings
    → top-k chunks as "context" in prompt
    → Groq LLM completion
    → JSON to browser (markdown in the answer)
```

---

## Project layout

```
rag-mini-project-main/
├── config.py              # Paths, model names, Flask/RAG settings (env-overridable)
├── main.py                # Flask app entrypoint
├── chunking.py            # PDF → JSON chunks
├── vector_embedding.py    # JSON chunks → joblib (vectors + metadata)
├── retrieve.py            # Query → top-k chunks + context string
├── response_LLM.py        # Context + query → Groq completion
├── hr_policy_chunks.json  # Example / regenerated chunk store
├── embedding.joblib       # Example / regenerated vectors (gitignored if absent)
├── data/                  # Put your source PDF here (see below)
├── templates/
│   └── index.html
├── static/
│   ├── script.js
│   └── style.css
├── requirements.txt
├── .env.example           # Template for secrets and optional settings
└── README.md
```

The repository may ship with `hr_policy_chunks.json` (and optionally `embedding.joblib`) so you can run the web UI after only installing dependencies and setting `GROQ_API_KEY`. If you replace the PDF, regenerate both files (see [Rebuild the index](#rebuild-the-index-after-changing-the-pdf)).

---

## Prerequisites

- **Python 3.11 or 3.12** is the safest choice. **3.13+** often works if wheels exist for `scikit-learn` and `torch` (used by Sentence-Transformers). Avoid mixing embedding models after you have built `embedding.joblib`: the query must use the **same** model as the index.
- A **[Groq](https://console.groq.com)** API key (free tier is enough for experiments).

---

## How to run

### 1. Clone and enter the project

```bash
cd /path/to/rag-mini-project-main
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -U pip
pip install -r requirements.txt
```

The first run will download the embedding model from Hugging Face (hundreds of MB). Optional: set `HF_TOKEN` in the environment if you hit rate limits.

### 4. Configure secrets

```bash
cp .env.example .env
```

Edit `.env` and set at least:

```env
GROQ_API_KEY=your_key_here
```

All supported variables are documented in `.env.example`.

### 5. Add your PDF (optional)

Place your HR policy PDF at:

`data/HR-Guide-Policy.pdf`

Or set `PDF_PATH` in `.env` to any path you prefer. If the file is missing, **skip** step 6 and use the bundled `hr_policy_chunks.json` / `embedding.joblib` if present.

### 6. Rebuild the index (only if you changed the PDF or paths)

```bash
python chunking.py
python vector_embedding.py
```

This writes (by default) `hr_policy_chunks.json` and `embedding.joblib` next to `config.py`. Paths can be overridden with `CHUNKS_JSON_PATH` and `EMBEDDING_PATH` in `.env`.

### 7. Start the web app

```bash
python main.py
```

Open **http://127.0.0.1:5001** (or the host/port you set with `FLASK_HOST` / `FLASK_PORT`; default avoids macOS AirPlay on 5000).

- Health check: **GET** `http://127.0.0.1:5001/health`
- Chat API: **POST** `/api/chat` with JSON `{"message": "..."}`

---

## Design choices (why this stack?)

| Choice | Reason |
|--------|--------|
| **Flask + vanilla JS** | Few moving parts; easy to read without a frontend build step. |
| **Sentence-Transformers (`all-mpnet-base-v2`)** | Strong general-purpose semantic similarity; runs locally (no paid embedding API for the demo). |
| **Cosine similarity in NumPy / scikit-learn** | No database to operate; fine for thousands of chunks; fails gracefully when scale grows (see limitations). |
| **joblib for vectors** | Simple persistence; load everything into RAM at import time—acceptable for a demo, wrong for huge corpora. |
| **Groq for the LLM** | Fast hosted inference with a straightforward HTTP API; keeps the “brain” separate from retrieval. |
| **`config.py` + `.env`** | One place for paths and knobs; avoids hard-coded filenames scattered across scripts. |

---

## Rebuild the index after changing the PDF

Whenever the source PDF or chunking logic changes:

1. `python chunking.py`
2. `python vector_embedding.py`
3. Restart Flask

If you change `EMBEDDING_MODEL_NAME` after building the index, **re-run `vector_embedding.py`** so vectors and queries stay aligned.

---

## FAQ

**Why RAG instead of “just asking ChatGPT”?**  
Generic models do not know your private handbook. RAG injects *your* text at query time and lets you enforce “answer from context only” in the prompt.

**Why not LangChain / LlamaIndex?**  
Those libraries save time at scale but add abstraction and version churn. Here the pipeline is explicit in a few files for learning and debugging.

**Why is the retriever file named `retrieve.py`?**  
It was renamed from a typo (`retrive.py`) for clarity and import hygiene.

**Is conversation history private or durable?**  
No. History lives in a Python list in `main.py` and is **lost on restart**. There is no database.

**What breaks first under load?**  
Loading the full embedding matrix and Sentence-Transformer model on **every worker process**; a single Flask process; no request timeouts on long LLM calls; no rate limiting. For production you would use a real vector DB, auth, structured logging, and async workers.

**Does the chunker understand every PDF layout?**  
No. `chunking.py` uses **PyPDF2** text extraction and HR-specific heuristics (`SECTION_MAPPING`, `POLICY_TITLES`). Scanned PDFs (images only) need OCR first.

**Was the README’s old “production-ready” claim accurate?**  
It was optimistic. Treat this repo as a **learning / prototype** unless you harden deployment, observability, and data governance yourself.

---

## Skeptical engineering review (honest limitations)

What a principal engineer would flag:

1. **Heavy imports at startup** — `retrieve.py` loads `embedding.joblib` and the embedding model when imported. First HTTP worker pays a large cold-start cost; multiple workers duplicate RAM.
2. **Global in-memory chat state** — Not safe with multiple processes or threads; use Redis or server-side sessions if you scale horizontally.
3. **Chunk overlap bug risk** — `hybrid_chunk` mixes word targets with sentence lists; verify chunk quality on your own PDFs.
4. **Prompt size** — Large `RAG_TOP_K` or long chunks can blow context limits or increase latency and cost.
5. **No automated tests** — Behavior is validated manually; regressions in chunking or retrieval are easy to miss.
6. **Filename / path drift (fixed in this revision)** — Chunking previously defaulted to a different JSON filename than `vector_embedding.py` expected; paths are now centralized in `config.py` and default to `hr_policy_chunks.json`.

---

## License and attribution

Use and modify for learning. If you fork publicly, keep notices for third-party models (Sentence-Transformers, Groq, NLTK data) compliant with their licenses and terms.
