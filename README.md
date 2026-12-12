# Enterprise Search — Citation-Grounded Q&A at Company Scale

A production-grade question-answering service that retrieves answers from company documents and **enforces a citation back to the exact source chunk** for every claim. Built as Project 6 in the portfolio series to prove: hybrid retrieval beats naive RAG, reranking beats raw vector similarity, and grounded citations make LLM answers auditable.

Benchmarked on **EnterpriseRAG-Bench** — a simulated company with ~500 questions across Slack, email, Jira, Confluence, and Google Drive.

---

## Why This Exists

Generic RAG chatbots hallucinate because they:
1. Use only dense (semantic) search, missing keyword matches for product names, ticket IDs, and jargon
2. Skip reranking, so the most relevant chunk often isn't first
3. Generate answers without enforcing that every sentence traces to a source document

This service fixes all three: **hybrid retrieval + Cohere reranking + enforced citations**.

---

## Architecture

```
                        ┌─────────────────────────────────────────────────┐
                        │              Enterprise Search Service           │
                        │                   FastAPI · port 8000            │
                        │                                                  │
  Company Docs ────────►│  Ingestion Pipeline                             │
  (Slack, Email,        │  load → chunk → embed → upsert                  │
   Jira, Confluence,    │         │                │                       │
   Drive)               │   Chunker           OpenAI                      │
                        │   (512 tok,         text-embedding-3-large       │
                        │    128 overlap)                                  │
                        │                         │                       │
                        │                    Qdrant (local/cloud)         │
                        │               dense vectors + sparse BM42        │
                        │                         │                       │
  POST /ask ───────────►│  Query Pipeline                                  │
  { question }          │  embed → hybrid search → Cohere rerank           │
                        │                         │                       │
                        │                    top-k chunks                 │
                        │                         │                       │
                        │                  LLM (Claude)                   │
                        │            generates answer + citations          │
                        │                         │                       │
  Response ◄────────────│  { answer, citations: [{chunk_id, doc_id,        │
  { answer,             │    source_type, excerpt, score}] }               │
    citations }         │                                                  │
                        │  Arize OpenTelemetry tracing per request         │
                        └─────────────────────────────────────────────────┘
```

**LangGraph** orchestrates the retrieval → rerank → generate pipeline as a typed state machine, so each stage is independently testable and observable.

---

## Stack

| Layer | Technology | Why |
|---|---|---|
| API | FastAPI + uvicorn | Async, typed, auto-docs at `/docs` |
| Embeddings | OpenAI `text-embedding-3-large` | Best-in-class dense embeddings (3072-dim) |
| Vector DB | Qdrant | Native hybrid search (dense + sparse BM42 in one query) |
| Reranking | Cohere Rerank 4.0 Pro | Cross-encoder; dramatically improves precision@k |
| Orchestration | LangGraph | Typed state machine; supports future multi-hop reasoning |
| Tracing | Arize + OpenTelemetry | Per-request spans with retrieval scores, latency, citations |
| Evals | RAGAS-style metrics | Factuality, context recall, context precision, P95/P99 latency |
| Dataset | EnterpriseRAG-Bench | 500 Qs across Slack, email, Jira, Confluence, Drive |
| Deployment | Docker + Cloud Run | Serverless scale-to-zero |

---

## API

| Endpoint | Description |
|---|---|
| `POST /ingest` | Ingest a document (or batch) into Qdrant |
| `POST /search` | Hybrid retrieval + rerank; returns ranked chunks |
| `POST /ask` | Full Q&A: retrieval → rerank → generate answer with citations |
| `GET /evals/{dataset}/metrics` | Run eval suite; returns factuality, recall, precision, latency |
| `GET /health` | Liveness check |

### POST /ask

```json
// Request
{
  "question": "What is the refund policy for enterprise customers?",
  "top_k": 10,
  "rerank_top_n": 3,
  "domain": "confluence"   // optional filter
}

// Response
{
  "answer": "Enterprise customers are eligible for a full refund within 30 days [1].",
  "citations": [
    {
      "ref": 1,
      "chunk_id": "conf-policy-42-chunk-3",
      "doc_id": "conf-policy-42",
      "source_type": "confluence",
      "title": "Enterprise Refund Policy",
      "excerpt": "Enterprise customers are eligible for a full refund within 30 days of purchase.",
      "score": 0.94
    }
  ],
  "latency_ms": 820
}
```

---

## Technical Concepts Implemented

### 1. Hybrid Retrieval (Dense + Sparse)
Qdrant's BM42 sparse encoder runs alongside dense vector search in a single query. Results are fused with Reciprocal Rank Fusion (RRF). This handles both semantic queries ("policy on refunds") and keyword queries ("JIRA-4521 status").
→ `src/retrieval/hybrid.py`

### 2. Cross-Encoder Reranking
After retrieval returns top-50 candidates, Cohere Rerank 4.0 Pro scores each candidate against the query using a cross-encoder (query and chunk are encoded together). This reorders results far more accurately than the bi-encoder used for retrieval.
→ `src/reranking/cohere_reranker.py`

### 3. Enforced Citations
The LLM prompt includes each chunk as a numbered reference `[1], [2], …`. A post-generation parser verifies every sentence contains at least one reference tag. If the LLM omits citations, the response is flagged `citation_incomplete: true` and no answer is returned.
→ `src/generation/citation_enforcer.py`

### 4. LangGraph Pipeline
The query path is a 4-node graph: `Embedder → HybridRetriever → CohereReranker → CitationGenerator`. Each node's input/output is a typed `TypedDict`, making it trivially mockable for unit tests.
→ `src/retrieval/graph.py`

### 5. RAGAS-style Evals
Three metrics computed offline against EnterpriseRAG-Bench:
- **Factuality**: LLM-as-judge scores whether the answer is grounded in the retrieved context
- **Context recall**: fraction of relevant chunks that were retrieved (using ground-truth answers)
- **Context precision**: fraction of retrieved chunks that are actually relevant
→ `src/evals/`

---

## Quick Start

```bash
git clone https://github.com/majidraza1228/enterpise-search.git
cd enterpise-search

# Install
python3.11 -m pip install -e ".[dev]"
npm install          # factory scripts only (Node ≥ 20)

# Configure
cp .env.example .env
# edit .env: add OPENAI_API_KEY, QDRANT_URL, COHERE_API_KEY, ANTHROPIC_API_KEY

# Start Qdrant locally (Docker)
docker run -p 6333:6333 qdrant/qdrant

# Run the service
make dev             # FastAPI on http://localhost:8000
# Interactive docs: http://localhost:8000/docs

# Run tests
make test

# Run all gates (lint + typecheck + tests + coverage)
make verify
```

---

## Running Tests

```bash
make test
# or
python3.11 -m pytest tests/ -v --cov=src --cov-report=term-missing
```

Tests use `FakeEmbedder`, `FakeQdrantClient`, and `FakeCohereReranker` from `tests/fakes/` — no live API calls in CI.

Expected output:
```
tests/test_health.py::test_health_returns_ok PASSED
...
Required test coverage of 80% reached. Total coverage: 87%
```

---

## Deployment

```bash
# Build
docker build -t enterprise-search .

# Run locally
docker run -p 8000:8000 --env-file .env enterprise-search

# Deploy to Cloud Run
gcloud run deploy enterprise-search \
  --image gcr.io/<PROJECT>/enterprise-search \
  --region us-central1 \
  --set-env-vars OPENAI_API_KEY=...,QDRANT_URL=...,COHERE_API_KEY=...
```

---

## Common Issues

| Symptom | Likely cause | Fix |
|---|---|---|
| `Import "qdrant_client" could not be resolved` | Missing dev install | `pip install -e ".[dev]"` |
| Qdrant connection refused | Qdrant not running | `docker run -p 6333:6333 qdrant/qdrant` |
| `COHERE_API_KEY not set` | Missing env var | Copy `.env.example` → `.env` and fill in key |
| Coverage < 80% | New code without tests | Add tests under `tests/` for the new module |
| pyright errors about `fastapi` | Wrong Python interpreter | Check `extraPaths` in `pyproject.toml` matches your site-packages path |

---

## Factory Pipeline

This repo uses the **Software Factory** pattern: every change starts from a spec in `specs/`, then flows through `planner → test-writer → builder → reviewer` sub-agents before a PR is opened. No spec, no code.

```
/new-spec "Add ingestion for Slack exports"
/ship-ticket specs/TASK-001-*.md
```

See `AGENTS.md` for the full pipeline and guardrail rules.
