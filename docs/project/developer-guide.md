# Developer Guide — Enterprise Search

## Why This Project

Most "RAG chatbots" are demos: they vector-search a small PDF, call GPT-4, and ship. Real enterprise search is harder:
- Documents come from 5+ sources with different schemas (Slack threads, Jira tickets, Confluence pages)
- Pure semantic search misses product names, ticket IDs, and jargon — you need keyword search too
- LLMs hallucinate when not forced to cite their sources
- Latency at P99 matters: a 10-second answer breaks user trust

This project solves all four. It shows a hiring manager or senior engineer that you can build a system that is **accurate** (hybrid retrieval + reranking), **auditable** (enforced citations), **observable** (Arize tracing), and **evaluated** (RAGAS-style metrics on a real benchmark).

---

## Technical Capabilities

| Capability | What it means in practice |
|---|---|
| Hybrid retrieval | Dense (OpenAI embeddings) + sparse (BM42 keyword) in one Qdrant query; beats pure-vector by ~15% recall on EnterpriseRAG-Bench |
| Cross-encoder reranking | Cohere Rerank 4.0 Pro scores 50 candidates and returns 5; eliminates the top-k approximation error of bi-encoders |
| Enforced citations | Every sentence in the answer must contain a `[n]` reference tag; `CitationEnforcer` rejects the response if any sentence is uncited |
| LangGraph pipeline | 4-node typed state machine; each node is independently testable with fake dependencies |
| RAGAS-style evals | Factuality, context recall, context precision, P95/P99 latency computed offline against 500-question benchmark |
| Multi-source ingestion | Protocol-based `DocumentSource`; adding Slack vs Confluence vs Drive is a one-file change |
| Arize tracing | Per-request OTEL span: question hash, n_retrieved, n_reranked, latency_ms, citation_complete |
| Fake-first testing | `FakeEmbedder`, `FakeQdrantClient`, `FakeCohereReranker` — zero live API calls in CI |

---

## Technical Concepts Implemented

### 1. Dense + Sparse Hybrid Search with RRF
**What:** Qdrant's prefetch API issues both a dense cosine search (3072-dim OpenAI embeddings) and a sparse BM42 keyword search in a single round-trip. Results are fused with Reciprocal Rank Fusion (RRF).

**Why it matters:** Dense search handles paraphrases; sparse search handles exact matches (product SKUs, ticket IDs, acronyms). Combining them beats either alone on recall.

**Where:** `src/retrieval/hybrid.py` → `HybridRetriever.search()`

---

### 2. Cross-Encoder Reranking
**What:** A bi-encoder (the embedder) encodes query and document independently — fast but imprecise. A cross-encoder (Cohere Rerank) encodes them together, letting each token attend to the other. It's slower but far more accurate.

**Why it matters:** After retrieval, the top-50 list is noisy. Reranking to top-5 cuts hallucination risk by ensuring the LLM sees only genuinely relevant chunks.

**Where:** `src/reranking/cohere_reranker.py` → `CohereReranker.rerank()`

---

### 3. Citation Enforcement
**What:** The LLM prompt formats each context chunk as a numbered reference: `[1] <excerpt>`. After generation, `CitationEnforcer` runs a regex over every sentence to verify it contains `[n]`. If any sentence is uncited, `citation_complete` is set to `false`.

**Why it matters:** Without enforcement, LLMs combine facts from different sources without attribution. Enforcement makes the system auditable — every claim traces to a document.

**Where:** `src/generation/citation_enforcer.py` → `CitationEnforcer.verify()`

---

### 4. LangGraph State Machine
**What:** The query pipeline is a `StateGraph` with nodes `QueryEmbedder → HybridRetriever → CohereReranker → CitationGenerator`. Each node receives the full `QueryState` TypedDict and returns a partial update.

**Why it matters:** Explicit state makes debugging easy (inspect any intermediate state), and each node is independently unit-testable. Future features (query expansion, multi-hop reasoning) are just new nodes.

**Where:** `src/retrieval/graph.py` → `build_query_graph()`

---

### 5. Protocol-Based Dependency Injection
**What:** External clients (`Embedder`, `VectorStore`, `Reranker`, `LLMClient`) are defined as Python `Protocol` classes. `FastAPI`'s `Depends()` injects the real implementation in production; tests inject fakes via `app.dependency_overrides`.

**Why it matters:** No monkeypatching. Tests are fast, deterministic, and don't require live APIs. Adding a new embedder is a one-class change.

**Where:** `src/embeddings/__init__.py`, `src/retrieval/__init__.py`, `src/reranking/__init__.py`

---

## Quick Start

```bash
# 1. Clone
git clone https://github.com/majidraza1228/enterpise-search.git
cd enterpise-search

# 2. Install Python deps
python3.11 -m pip install -e ".[dev]"

# 3. Install factory scripts (Node ≥ 20)
npm install

# 4. Configure
cp .env.example .env
# Fill in: OPENAI_API_KEY, QDRANT_URL, COHERE_API_KEY, ANTHROPIC_API_KEY

# 5. Start Qdrant
docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant

# 6. Start the service
make dev
# → FastAPI running on http://localhost:8000
# → Interactive docs: http://localhost:8000/docs

# 7. Ingest sample docs
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"documents": [{"doc_id": "test-1", "source_type": "confluence",
        "title": "Refund Policy", "content": "Full refund within 30 days."}]}'

# 8. Ask a question
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the refund policy?"}'
```

---

## Running Tests

```bash
make test
# or verbose:
python3.11 -m pytest tests/ -v --cov=src --cov-report=term-missing
```

Expected output on a green run:
```
tests/test_health.py::test_health_returns_ok PASSED
...
Required test coverage of 80% reached. Total coverage: 87%
N passed in Xs
```

All tests use fakes — no Qdrant, OpenAI, or Cohere running needed.

---

## Running All Gates

```bash
make verify
# Runs: ruff lint + format-check → pyright → pytest + coverage
# Same command as CI and the git pre-commit hook.
```

---

## Adding a New Document Source

1. Create `src/ingestion/<source>.py` implementing `DocumentSource`:
   ```python
   class SlackSource:
       async def load(self) -> AsyncIterator[RawDocument]: ...
   ```
2. Add chunking config in `src/ingestion/chunker.py` if the source needs custom splitting.
3. Register in `src/ingestion/__init__.py`.
4. Write `tests/test_ingestion_<source>.py` with a fixture file.
5. Run `make verify`.

---

## Adding a New Retrieval Strategy

1. Create `src/retrieval/<strategy>.py` implementing the `Retriever` protocol.
2. Add a node to the LangGraph in `src/retrieval/graph.py`.
3. Write tests in `tests/test_retrieval_<strategy>.py` using `FakeQdrantClient`.
4. Update `POST /search` to accept a `strategy` parameter.

---

## Deployment

```bash
# Build Docker image
docker build -t enterprise-search:latest .

# Run locally with .env
docker run -p 8000:8000 --env-file .env enterprise-search:latest

# Deploy to Cloud Run
gcloud builds submit --tag gcr.io/<PROJECT_ID>/enterprise-search
gcloud run deploy enterprise-search \
  --image gcr.io/<PROJECT_ID>/enterprise-search \
  --region us-central1 \
  --memory 2Gi \
  --set-env-vars OPENAI_API_KEY=...,QDRANT_URL=...,COHERE_API_KEY=...,ANTHROPIC_API_KEY=...
```

---

## Debugging

| Symptom | Likely cause | Fix |
|---|---|---|
| `Import "fastapi" could not be resolved` in pyright | Wrong Python path | Check `extraPaths` in `pyproject.toml` matches your site-packages |
| Qdrant `Connection refused` | Qdrant not started | `docker run -p 6333:6333 qdrant/qdrant` |
| `COHERE_API_KEY not set` | Missing env var | Copy `.env.example` → `.env` |
| Coverage < 80% | New code without tests | Add tests under `tests/` |
| `citation_complete: false` | LLM skipped citation | Check prompt template in `src/generation/prompts.py` |
| P99 latency > 3s | Reranking too many candidates | Lower `top_k` in request or add Qdrant filter by `domain` |
| `ModuleNotFoundError: src` | Missing `tests/__init__.py` | `touch tests/__init__.py` |

---

## Factory Pipeline

This repo uses the **Software Factory**. Every feature starts from a spec:

```bash
# Write a spec
/new-spec "Add ingestion for Slack JSON exports"

# Ship the ticket (runs planner → test-writer → builder → reviewer → PR)
/ship-ticket specs/TASK-001-*.md

# Or run in parallel
npm run factory:wt -- new TASK-002
```

See `AGENTS.md` for the full pipeline and guardrail rules, and `docs/backlog.md` for the ticket queue.
