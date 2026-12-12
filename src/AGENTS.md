@../AGENTS.md

# src/ rules

- One package per concern: `ingestion`, `embeddings`, `retrieval`, `reranking`, `generation`, `evals`, `api`
- Each package has an `__init__.py` that re-exports its public interface only
- All external I/O (OpenAI, Qdrant, Cohere) is behind a typed Protocol so tests can inject fakes
- No `print()` — use `logging.getLogger(__name__)`
- Pydantic models go in a `models.py` per package; never import cross-package models directly (use the public `__init__`)
