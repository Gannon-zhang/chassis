.PHONY: install test lint format format-fix typecheck clean

install:
	uv pip install -e chassis/packages/core
	uv pip install -e chassis/packages/repo
	uv pip install -e chassis/packages/auth
	uv pip install -e chassis/packages/cache
	uv pip install -e chassis/packages/admin
	uv pip install -e chassis/packages/security
	uv pip install -e chassis/packages/storage

test:
	cd chassis && pytest -v --tb=short

lint:
	cd chassis && ruff check .

format:
	cd chassis && ruff format . --check

format-fix:
	cd chassis && ruff format .

typecheck:
	cd chassis && pyright

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
