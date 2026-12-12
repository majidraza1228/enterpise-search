# Architecture — Enterprise Search

## System Overview

Enterprise Search is a retrieval-augmented generation (RAG) service designed for company-scale document corpora. Documents from Slack, email, Jira, Confluence, and Google Drive are ingested, chunked, embedded with OpenAI `text-embedding-3-large`, and stored in Qdrant with both dense and sparse (BM42) vectors. At query time, a 4-stage LangGraph pipeline — embed query → hybrid search → Cohere rerank → LLM generate — produces an answer with inline citations that trace back to the exact source chunk. Every request emits an OpenTelemetry span to Arize for observability.

---

## Component Diagram

```mermaid
flowchart TD
    subgraph Ingestion
        A[Document Source\nSlack / Email / Jira\nConfluence / Drive] --> B[Chunker\n512 tok / 128 overlap]
        B --> C[OpenAI Embedder\ntext-embedding-3-large]
        C --> D[(Qdrant\ndense + sparse BM42)]
    end

    subgraph Query Pipeline
        E[POST /ask\n{ question }] --> F[Query Embedder]
        F --> G[Hybrid Retriever\ndense + BM42 fusion\nRRF scoring]
        G --> D
        D --> G
        G --> H[Cohere Reranker\nRerank 4.0 Pro\ntop-k → top-n]
        H --> I[Citation Generator\nClaude + enforcer]
        I --> J[Response\n{ answer, citations }]
    end

    subgraph Observability
        K[Arize OTEL\nspan per request\nretrieval scores\nlatency\ncitations]
    end

    E --> K
    J --> K
```

---

## API Reference

### POST /ingest
Ingest one or more documents.

```
Request:
{
  "documents": [
    {
      "doc_id": "conf-policy-42",
      "source_type": "confluence" | "slack" | "email" | "jira" | "drive",
      "title": "Enterprise Refund Policy",
      "content": "...",
      "metadata": { "author": "...", "url": "..." }
    }
  ]
}

Response: 200
{
  "ingested": 1,
  "chunks_created": 8,
  "collection": "enterprise-docs"
}
```

### POST /search
Hybrid retrieval + reranking; raw chunk results.

```
Request:  { "query": string, "top_k": int=50, "rerank_top_n": int=10, "domain"?: string }
Response: 200 { "results": [{ "chunk_id", "doc_id", "source_type", "excerpt", "score" }] }
```

### POST /ask
Full Q&A: retrieval → rerank → answer with citations.

```
Request:  { "question": string, "top_k"?: int=50, "rerank_top_n"?: int=5, "domain"?: string }
Response: 201
{
  "answer": "...[1]...[2]...",
  "citations": [
    { "ref": 1, "chunk_id": "...", "doc_id": "...", "source_type": "confluence",
      "title": "...", "excerpt": "...", "score": 0.94 }
  ],
  "latency_ms": 820,
  "citation_complete": true
}
```

### GET /evals/{dataset}/metrics
Run offline eval suite against a named dataset (e.g. `enterpriserag-bench`).

```
Response: 200
{
  "dataset": "enterpriserag-bench",
  "factuality": 0.84,
  "context_recall": 0.79,
  "context_precision": 0.71,
  "p95_latency_ms": 1240,
  "p99_latency_ms": 2100,
  "n_questions": 500
}
```

### GET /health
```
Response: 200 { "status": "ok" }
```

---

## Data Flow — Happy Path

```
User: POST /ask { "question": "What is the refund policy?" }
  │
  ▼
1. QueryEmbedder: embed question → 3072-dim dense vector
  │
  ▼
2. HybridRetriever: query Qdrant with dense + BM42 sparse
   └─ returns top-50 candidates, RRF-fused scores
  │
  ▼
3. CohereReranker: POST to Cohere API with [question, chunk_1, ..., chunk_50]
   └─ returns top-5 candidates, reranked by cross-encoder score
  │
  ▼
4. CitationGenerator:
   a. Build prompt: system instructions + numbered reference blocks [1]...[5]
   b. POST to Anthropic Claude API
   c. CitationEnforcer: verify every sentence contains [n] tag
   d. Build citations array from chunk metadata
  │
  ▼
5. Arize OTEL: emit span { question, n_retrieved, n_reranked, latency_ms, citation_complete }
  │
  ▼
Response: { answer, citations, latency_ms, citation_complete: true }
```

---

## Component Responsibilities

### `src/ingestion/`
Loads raw documents from each source type, splits into 512-token chunks (128-token overlap), attaches metadata (`doc_id`, `source_type`, `chunk_index`, `title`, `url`), and upserts dense + sparse vectors to Qdrant. The `DocumentSource` protocol makes adding new source types a one-file change.

### `src/embeddings/`
Thin wrapper around OpenAI's `text-embedding-3-large` with batching (up to 2048 items/call), retry logic, and a typed `Embedder` protocol so tests inject `FakeEmbedder` without network calls.

### `src/retrieval/`
Builds the LangGraph `QueryGraph` (Embedder → HybridRetriever → CohereReranker nodes). The `HybridRetriever` queries Qdrant's prefetch API for dense + sparse vectors and fuses them with RRF. All Qdrant I/O is behind a `VectorStore` protocol.

### `src/reranking/`
Wraps Cohere's `/v2/rerank` endpoint. Takes a list of `(query, chunk)` pairs and returns them ordered by cross-encoder score. `FakeCohereReranker` returns the input list in reverse order for deterministic tests.

### `src/generation/`
Builds the system + user prompt with numbered reference blocks, calls Claude, and runs `CitationEnforcer` to verify every sentence links to at least one `[n]` reference. If enforcement fails, sets `citation_complete: false`.

### `src/evals/`
Loads EnterpriseRAG-Bench fixture files, runs the full pipeline with mocked LLM/retrieval, and computes factuality (LLM-as-judge), context recall, context precision, P95/P99 latency.

### `src/api/`
FastAPI application factory (`build_app()`). Routes delegate to service classes; dependency injection via `Depends()` makes every external client swappable in tests.
