@../AGENTS.md

# tests/ rules

- Use `pytest` + `httpx.AsyncClient(app=app, base_url="http://test")` for API tests
- Each test file maps to one spec AC group: `test_AC1_*.py`, or grouped in one file by feature
- Test names start with the AC id: `def test_AC3_irreversible_pauses_run`
- Inject fakes via constructor/dependency injection — never monkeypatch `src/` internals
- No real network calls; use `FakeEmbedder`, `FakeQdrant`, `FakeCohereReranker` from `tests/fakes/`
- `tests/__init__.py` must exist so pytest uses project root as package root (prevents shadowing `src/`)
