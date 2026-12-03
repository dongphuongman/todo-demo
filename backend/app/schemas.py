"""Pydantic request/response schemas."""

from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, Field, field_serializer, field_validator


class TodoCreate(BaseModel):
    """Request body for POST /api/todos."""

    title: str = Field(..., min_length=1, max_length=200)

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, v: str) -> str:
        """Strip title and reject if empty after strip."""
        if isinstance(v, str):
            v = v.strip()
        if not v:
            raise ValueError("title cannot be only whitespace")
        return v


class TodoUpdate(BaseModel):
    """Request body for PATCH /api/todos/{id}."""

    title: str | None = Field(None, min_length=1, max_length=200)
    completed: bool | None = None

    @field_validator("title", mode="before")
    @classmethod
    def validate_title_on_update(cls, v: str | None) -> str:
        """Strip title and reject null/whitespace-only values.

        This validator only runs when ``title`` is explicitly present in the
        request body (Pydantic does not validate defaults), so an omitted
        title is still allowed while an explicit ``null`` returns 422.
        """
        if v is None:
            raise ValueError("title cannot be null")
        if isinstance(v, str):
            v = v.strip()
        if not v:
            raise ValueError("title cannot be only whitespace")
        return v


class TodoResponse(BaseModel):
    """Response schema for a todo item."""

    id: int
    title: str
    completed: bool
    created_at: datetime

    model_config = {"from_attributes": True}

    @field_serializer("created_at")
    def serialize_created_at(self, value: datetime) -> str:
        """Serialize created_at as ISO-8601 with UTC offset."""
        if value.tzinfo is None:
            # SQLite doesn't store tzinfo, so assume UTC.
            value = value.replace(tzinfo=timezone.utc)
        return value.isoformat()


class HealthResponse(BaseModel):
    """Response schema for GET /api/health."""

    status: str
