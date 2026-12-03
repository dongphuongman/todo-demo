"""Shared pytest fixtures: isolated SQLite DB per test and a TestClient."""

from __future__ import annotations

import os
from collections.abc import Generator

# Must be set before importing the app so the module-level default engine
# (used by the startup lifespan) never touches the real todos.db file.
os.environ["DATABASE_URL"] = "sqlite://"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def session_factory(tmp_path) -> Generator[sessionmaker, None, None]:
    """Provide a sessionmaker bound to a fresh SQLite file per test."""
    db_path = tmp_path / "test_todos.db"
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(bind=engine)

    yield factory

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture()
def client(session_factory) -> Generator[TestClient, None, None]:
    """Provide a TestClient backed by a fresh SQLite file per test.

    Each test gets its own temporary database file so tests never share
    state and can run in any order.
    """

    def override_get_db() -> Generator:
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
