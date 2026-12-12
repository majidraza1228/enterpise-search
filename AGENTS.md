# Enterprise Search: rules for every coding agent

This file is the single source of project rules for every coding agent: Claude Code, GitHub Copilot,
OpenAI Codex, Cursor and others. `CLAUDE.md` imports it. Nested `AGENTS.md` files in `src/`, `tests/`
and `specs/` add rules for those directories; the closest one wins.

## What this is
An enterprise question-answering service: ingest company documents, chunk and embed them, store in
Qdrant for hybrid (dense + sparse) retrieval, rerank with Cohere, then generate answers with enforced
citations back to the source document. Benchmarked on EnterpriseRAG-Bench (~500 Qs across Slack,
email, Jira, Confluence, Drive).

## Commands
- `pip install -e ".[dev]"`: install with dev extras
- `make verify`: ruff lint + format-check + pyright typecheck + pytest with coverage. **Must pass before any PR.**
- `make dev`: start the FastAPI server on port 8000 with reload
- `npm run factory:wt -- new TASK-NNN`: isolated git worktree + branch for a ticket
- `npm run factory:trace`: summary of the last Claude Code session's hook trace

## Layout
- `src/`: app packages; see `src/AGENTS.md`
  - `src/ingestion/`: document loading, chunking, metadata extraction
  - `src/embeddings/`: OpenAI `text-embedding-3-large` wrapper
  - `src/retrieval/`: Qdrant hybrid (dense + sparse BM42) search
  - `src/reranking/`: Cohere Rerank 4.0 Pro wrapper
  - `src/generation/`: answer synthesis with enforced citations
  - `src/evals/`: RAGAS factuality, context recall/precision, latency metrics
  - `src/api/`: FastAPI routes
- `tests/`: pytest via `httpx.AsyncClient(app=app)`; see `tests/AGENTS.md`
- `specs/`: one spec per ticket; see `specs/AGENTS.md`
- `.claude/agents/`: pipeline stage instructions
- `.claude/skills/`: reusable procedures
- `.claude/hooks/`: Claude Code gates
- `scripts/factory/`: worktrees, parallel runs, secret scan, trace report
- `.githooks/`: git gates
- `.factory/` (git-ignored): traces and verify logs

## Conventions
- Python 3.11+, strict `pyright` (`strict = true` in `pyproject.toml`)
- All models are Pydantic v2 `BaseModel`; validation at system boundaries only
- FastAPI routes return typed response models; use `status_code=` explicitly
- Errors: `{"error": "CODE", "detail": "..."}` (400/404/422); FastAPI validation returns `{"detail": [...]}`
- List endpoints return `{"data": [...], "meta": {"total": n}}`
- No `print()` in `src/`; use the stdlib `logging` module
- No new dependencies without justification in the spec
- Commit subjects: `TASK-NNN:`, `factory:`, `chore:`, `docs:`, or `fix:`

## The pipeline: Spec → Plan → Test → Build → Review → PR
**No spec, no code.** Every change starts from a spec in `specs/` with status `ready`.

| Stage | Instructions | Output |
|---|---|---|
| Spec | `.claude/skills/write-spec/SKILL.md` | `specs/TASK-NNN-*.md`, status `ready` |
| Plan + Design | `.claude/agents/planner.md` | Design + Implementation plan, status `planned` |
| Test (red) | `.claude/agents/test-writer.md` | failing tests named by AC id, status `in_progress` |
| Build (green) | `.claude/agents/builder.md` | smallest `src/` change, `make verify` green, status `in_review` |
| Review | `.claude/agents/reviewer.md` | verdict in the spec's Review notes |
| PR | `.claude/commands/ship-ticket.md` (PR step) | PR linking spec, with verdict and verify result |

- Work on `feat/task-NNN-...` branches (or worktrees from `npm run factory:wt`), never on `main`.
- Write tests before code; never change tests in the Build stage to make them pass.
- A PR that changes `src/` must update its `specs/TASK-*.md` with `**Verdict:** APPROVE`.

## Guardrails (never bypass)
- Do not edit: `.env*`, `.githooks/`, `.claude/hooks/`, `.claude/settings.json`,
  `.github/workflows/`, `scripts/factory/`, `pyproject.toml`, `Makefile` (quality targets only)
- No secrets in code; read from env vars; document in `.env.example`
- Never skip tests (`@pytest.mark.skip`, `-k not`, coverage threshold changes)
- Never `--no-verify`, force-push, push to `main`, or `rm -rf`
