.PHONY: install test lint format typecheck clean up down

install:
	pip install -e shared/src
	pip install -e services/database
	pip install -e services/gateway

test:
	pytest -v --tb=short

lint:
	ruff check .

format:
	ruff format . --check

format-fix:
	ruff format .

typecheck:
	pyright

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +

up:
	docker compose up --build

down:
	docker compose down
