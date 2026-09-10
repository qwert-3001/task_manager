start:
	uv run fastapi dev --reload

check:
	uv run ruff check .
check-format:
	uv run ruff format --check
check-fix:
	uv run ruff format .

test:
	uv run pytest -rap

test-cov:
	uv run pytest --cov --cov-branch --cov-report=term-missing
	uv run coverage report --omit="app/tests/*,app/conftest.py" --show-missing

docker-up:
	docker compose up --build
docker-down:
	docker compose --profile test down
docker-test:
	docker compose --profile test run --build --rm tests