from __future__ import annotations

import os
from collections.abc import Iterator
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from memento import db
from memento.auth import hash_password
from memento.config import Settings
from memento.deps import get_today
from memento.main import create_app
from memento.migrate import upgrade
from memento.routers.auth import throttle

TEST_DATABASE_URL = os.environ.get(
    "MEMENTO_TEST_DATABASE_URL",
    "postgresql+psycopg://memento:memento@127.0.0.1:54329/memento_test",
)
PASSWORD = "correct horse battery staple"
TODAY = date(2026, 12, 17)


@pytest.fixture(scope="session")
def engine():
    engine = create_engine(TEST_DATABASE_URL)
    with engine.begin() as connection:
        connection.execute(text("drop schema public cascade"))
        connection.execute(text("create schema public"))
    upgrade(TEST_DATABASE_URL)  # the tests run against the real migrations
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings(
        _env_file=None,
        database_url=TEST_DATABASE_URL,
        password_hash=hash_password(PASSWORD),
        secret_key="test-secret-key",
    )


@pytest.fixture
def anonymous(engine, settings) -> Iterator[TestClient]:
    """A client that has not logged in, on an empty database."""
    with engine.begin() as connection:
        tables = connection.execute(
            text("select tablename from pg_tables where schemaname = 'public'")
        ).scalars()
        names = [name for name in tables if name != "alembic_version"]
        connection.execute(text(f"truncate {', '.join(names)} restart identity cascade"))

    def get_session() -> Iterator[Session]:
        with Session(engine, expire_on_commit=False) as session:
            yield session

    throttle.reset()
    app = create_app(settings)
    app.dependency_overrides[db.get_session] = get_session
    app.dependency_overrides[get_today] = lambda: TODAY
    with TestClient(app) as client:
        yield client


@pytest.fixture
def client(anonymous: TestClient) -> TestClient:
    """A logged-in client."""
    response = anonymous.post("/api/auth/login", json={"password": PASSWORD})
    assert response.status_code == 200
    return anonymous


@pytest.fixture
def profile(client: TestClient) -> dict:
    """A profile born on 1990-05-15 with a deadline at 85."""
    body = {"birth_date": "1990-05-15", "sex": "M", "deadline_mode": "age", "deadline_age": 85}
    response = client.put("/api/profile", json=body)
    assert response.status_code == 200
    return response.json()
