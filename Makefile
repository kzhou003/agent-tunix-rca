.PHONY: help install dev-install run run-sync run-simple test test-async lint format clean

help:
	@echo "Available commands:"
	@echo "  make install       - Install dependencies"
	@echo "  make dev-install   - Install with dev dependencies"
	@echo "  make run           - Run the RCA agent (async by default)"
	@echo "  make run-sync      - Run the RCA agent (synchronous)"
	@echo "  make run-simple    - Run simple RCA example"
	@echo "  make test          - Run tests"
	@echo "  make test-async    - Run async tests only"
	@echo "  make lint          - Run linting checks"
	@echo "  make format        - Format code"
	@echo "  make clean         - Remove build artifacts"

install:
	uv sync

dev-install:
	uv sync --all-extras

run:
	uv run python -m sregym_rca_agent.main

run-sync:
	uv run python -c "from sregym_rca_agent.main import main_sync; main_sync()"

run-simple:
	uv run python -m sregym_rca_agent.examples.simple_rca

test:
	uv run pytest -v

test-async:
	uv run pytest -v -m asyncio

lint:
	uv run ruff check .
	uv run black --check .

format:
	uv run black .
	uv run ruff check --fix .

clean:
	rm -rf .pytest_cache
	rm -rf __pycache__
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
