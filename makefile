start:
	uv run fastapi dev --reload

check:
	uv run ruff check . && uv run ruff format --check .