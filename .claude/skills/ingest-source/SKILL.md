---
name: ingest-source
description: Add a new document source type to the ingestion pipeline. Use when a new connector (Slack, Confluence, Jira, Drive, email) needs to be wired in.
allowed-tools: Read, Grep, Glob, Write, Edit, Bash
---

# Add a new ingestion source

1. Read `src/ingestion/AGENTS.md`, `src/ingestion/base.py`, and an existing connector (e.g. `slack.py`) for the pattern.
2. Create `src/ingestion/<source>.py` implementing `DocumentSource` protocol: `load() -> AsyncIterator[RawDocument]`.
3. Add the chunking config to `src/ingestion/chunker.py` if the source needs custom chunking.
4. Register the source in `src/ingestion/__init__.py`.
5. Write a test in `tests/test_ingestion_<source>.py` using a fake filesystem fixture.
6. Run `make verify` and confirm it passes.
7. Add a row to `docs/backlog.md` for any follow-up work.
