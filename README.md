# MediQuery
![UI](docs/mediqueryui.png)
MediQuery is a RAG system for clinical question answering where you ask a medical question, it searches a database of PubMed abstracts and returns a grounded answer with citations. The twist is that I deliberately chose BioBERT over a generic embedding model, and the difference is real.

---

## The embedding problem

Most RAG tutorials use `all-MiniLM` or similar general-purpose models. They work fine for general text. But medical language is different.

Ask a generic model to compare `myocardial infarction` and `heart attack` — they end up reasonably close but not nearly as close as they should be. Ask BioBERT the same thing — it trained on 18 billion words of PubMed and PMC papers, so it deeply understands that these are the same thing. That difference compounds across thousands of retrieval operations.

For a system where someone might ask about `acute MI management` and the relevant paper talks about `heart attack treatment`, that gap matters.


---

## How it works
You ask: "What's the first-line treatment for hypertension?"
↓
BioBERT converts your question into a 768-dimensional vector
↓
ChromaDB searches 160+ PubMed chunks using MMR retrieval
↓
Top 5 most relevant chunks get passed to Llama 3.1 8B
↓
Answer generated using only those sources, with citations

The whole pipeline runs in about 15-20 seconds. Most of that is the LLM call.

![REASONING](docs/mediqueryanswer.png)

---

## Things I learned building this

**Chunk size is not a trivial decision.** I tried 256, 512, and 1024 characters. At 256 the retrieved chunks lacked clinical context — single sentences floating without meaning. At 1024 the LLM got confused by too much irrelevant text in each chunk. 512 with 64-character overlap was the sweet spot for PubMed abstracts.

**MMR retrieval changed the answer quality noticeably.** Without it, all 5 retrieved chunks were often from the same abstract, just slightly different sentences. MMR (Max Marginal Relevance) balances similarity with diversity — you get 5 chunks that each add something new to the context.

**Low temperature matters for medical answers.** At 0.7 the LLM would occasionally phrase things confidently that weren't directly in the sources. At 0.1 it sticks closely to what it was given and flags uncertainty when the sources aren't enough.

**The HuggingFace Inference API is moving fast.** I ran into three different breaking changes during development — models moving between providers, task names changing, chain APIs being deprecated. Good reminder that pinning dependency versions matters.

---

## Stack

- **BioBERT** (`dmis-lab/biobert-base-cased-v1.2`) — embeddings
- **ChromaDB** — vector store, persisted to disk
- **LangChain LCEL** — RAG pipeline using the modern pipe syntax
- **Llama 3.1 8B** — answer generation via HuggingFace Inference API
- **FastAPI** — backend API with Pydantic validation
- **React + Vite** — frontend with citation cards
- **NCBI Entrez / PubMed** — free data source, no API key needed

---

## Running it locally

You'll need Python 3.11+, Node 20+, and a free HuggingFace account.

```bash
git clone https://github.com/yourusername/mediquery.git
cd mediquery

python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# add your HF_TOKEN and email
```

Backend:
```bash
uvicorn app.main:app --reload --port 8000
```

Frontend (new terminal):
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` then seed the knowledge base:

```bash
curl -X POST http://localhost:8000/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{"query": "hypertension treatment guidelines", "max_results": 20}'
```

---

## Running with Docker

```bash
docker-compose up --build
```

Frontend at `http://localhost`, API docs at `http://localhost:8000/docs`.

---

## Project structure
app/
├── api/routes.py           # FastAPI endpoints
├── core/
│   ├── config.py           # pydantic-settings
│   ├── embeddings.py       # BioBERT loader
│   ├── vectorstore.py      # ChromaDB + MMR retriever
│   └── rag_chain.py        # LangChain LCEL pipeline
├── ingestion/
│   ├── pubmed_fetcher.py   # NCBI Entrez API
│   ├── chunker.py          # text splitting
│   └── pipeline.py         # orchestrator
└── models/schemas.py       # Pydantic models
frontend/src/
└── App.jsx

---

![API](docs/api.png)

## What's next

A few things I want to explore:

- Adding a reranking step with a cross-encoder model before passing chunks to the LLM
- Comparing retrieval quality between BioBERT and a general model quantitatively
- Adding conversation memory so follow-up questions work naturally

---

*Not medical advice. For research purposes only.*