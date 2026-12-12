.PHONY: verify lint format typecheck test dev install

PYTHON := python3.11
SRC := src
TESTS := tests
# Ensure nvm's Node is used so pyright doesn't hit conda's broken SQLite
export PATH := $(HOME)/.nvm/versions/node/v22.23.2/bin:$(PATH)

install:
	$(PYTHON) -m pip install -e ".[dev]"

verify: lint typecheck test

lint:
	$(PYTHON) -m ruff check $(SRC) $(TESTS)
	$(PYTHON) -m ruff format --check $(SRC) $(TESTS)

format:
	$(PYTHON) -m ruff format $(SRC) $(TESTS)
	$(PYTHON) -m ruff check --fix $(SRC) $(TESTS)

typecheck:
	$(PYTHON) -m pyright $(SRC)

test:
	$(PYTHON) -m pytest $(TESTS) --cov=$(SRC) --cov-fail-under=80 --cov-report=term-missing -q

dev:
	$(PYTHON) -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
