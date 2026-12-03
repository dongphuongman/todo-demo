"""FastAPI application entry point and configuration.

Run with: ``uvicorn app.main:app --reload --port 8000`` from the ``backend/``
directory.
"""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routes import router

DEFAULT_ALLOWED_ORIGINS = "http://localhost:5173"

# Comma-separated list of allowed origins, e.g.
# ALLOWED_ORIGINS="http://localhost:5173,https://todo.example.com"
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", DEFAULT_ALLOWED_ORIGINS).split(",")
    if origin.strip()
]


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Create database tables on startup if they do not exist yet."""
    init_db()
    yield


app = FastAPI(title="Todo Demo API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)

app.include_router(router, prefix="/api")
