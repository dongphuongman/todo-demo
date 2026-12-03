"""SQLAlchemy engine, session factory and declarative base.

The database URL is read from the ``DATABASE_URL`` environment variable and
defaults to a SQLite file ``todos.db`` relative to the process working
directory (the ``backend/`` folder when the app is started as documented).
"""

from __future__ import annotations

import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./todos.db")

# ``check_same_thread`` must be disabled for SQLite because FastAPI may use a
# different thread per request. It is a no-op for other backends.
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=_connect_args, future=True)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


class Base(DeclarativeBase):
    """Declarative base class for all ORM models."""


def get_db() -> Generator[Session, None, None]:
    """Yield a request-scoped database session and always close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables that do not exist yet."""
    # Import for side effects so the models are registered on ``Base.metadata``.
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
