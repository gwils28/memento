.PHONY: setup up down logs test-db check check-fast fmt dev-api dev-web

TEST_DB = memento-test-db
TEST_URL = postgresql+psycopg://memento:memento@127.0.0.1:54329/memento_test

setup:  ## Create .env (asks for the access password)
	cd backend && uv run python ../scripts/setup.py

up:  ## Build and start the application on http://127.0.0.1:8090
	docker compose up --build -d

down:
	docker compose down

logs:
	docker compose logs -f app

test-db:  ## Throwaway PostgreSQL for the backend tests
	@docker start $(TEST_DB) 2>/dev/null || docker run -d --name $(TEST_DB) \
		-e POSTGRES_USER=memento -e POSTGRES_PASSWORD=memento -e POSTGRES_DB=memento_test \
		-p 127.0.0.1:54329:5432 --tmpfs /var/lib/postgresql/data postgres:17
	@until docker exec $(TEST_DB) pg_isready -q -U memento; do sleep 0.5; done

check-fast: test-db  ## Lint and tests
	cd backend && uv run ruff format --check . && uv run ruff check . && uv run pytest -q
	cd frontend && npm run check && npm test

check: check-fast  ## Everything CI runs
	cd frontend && npm run build

fmt:
	cd backend && uv run ruff format . && uv run ruff check --fix .

dev-api: test-db  ## API with reload on :8010, against the test database (password: dev)
	cd backend && MEMENTO_DATABASE_URL=$(TEST_URL) MEMENTO_SECRET_KEY=dev \
		MEMENTO_PASSWORD_HASH="$$(uv run python -c 'from memento.auth import hash_password as h; print(h("dev"))')" \
		sh -c 'uv run python -m memento.migrate && uv run uvicorn --factory memento.main:create_app --reload --port 8010'

dev-web:  ## Frontend with hot reload, proxying /api to :8010
	cd frontend && npm run dev
