"""Regression tests for the code review findings.

Covers:
- whitespace-only title rejected with 422 (create and patch),
- created_at serialized as ISO-8601 with a UTC offset,
- deterministic ordering when created_at values are identical,
- PATCH with an explicit null title rejected with 422.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from app.models import Todo


# --- Finding 2: whitespace-only title ---------------------------------------


@pytest.mark.parametrize("title", ["     ", "\t", "\n", " \t\n "])
def test_create_todo_whitespace_only_title_rejected(client, title: str) -> None:
    """POST with a whitespace-only title returns 422."""
    response = client.post("/api/todos", json={"title": title})
    assert response.status_code == 422

    data = response.json()
    assert data["detail"][0]["loc"] == ["body", "title"]


def test_create_todo_title_is_stripped(client) -> None:
    """A valid title surrounded by whitespace is stored stripped."""
    response = client.post("/api/todos", json={"title": "  Buy milk  "})
    assert response.status_code == 201
    assert response.json()["title"] == "Buy milk"


def test_patch_whitespace_only_title_rejected(client) -> None:
    """PATCH with a whitespace-only title returns 422 and changes nothing."""
    todo_id = client.post("/api/todos", json={"title": "task"}).json()["id"]

    response = client.patch(f"/api/todos/{todo_id}", json={"title": "   "})
    assert response.status_code == 422

    assert client.get("/api/todos").json()[0]["title"] == "task"


def test_patch_title_is_stripped(client) -> None:
    """PATCH strips surrounding whitespace from a valid title."""
    todo_id = client.post("/api/todos", json={"title": "old"}).json()["id"]

    response = client.patch(f"/api/todos/{todo_id}", json={"title": "  new  "})
    assert response.status_code == 200
    assert response.json()["title"] == "new"


# --- Finding 1: created_at timezone offset ----------------------------------


def test_create_response_created_at_has_utc_offset(client) -> None:
    """POST response created_at is ISO-8601 with an explicit UTC offset."""
    created_at = client.post("/api/todos", json={"title": "task"}).json()["created_at"]

    # Must carry an offset, not a naive timestamp.
    assert created_at.endswith("+00:00") or created_at.endswith("Z")

    parsed = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    assert parsed.tzinfo is not None
    assert parsed.utcoffset().total_seconds() == 0


def test_list_response_created_at_has_utc_offset(client) -> None:
    """GET /api/todos serializes created_at with a UTC offset."""
    client.post("/api/todos", json={"title": "task"})

    created_at = client.get("/api/todos").json()[0]["created_at"]
    parsed = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    assert parsed.utcoffset() == timezone.utc.utcoffset(None)


def test_naive_created_at_in_db_is_serialized_as_utc(client, session_factory) -> None:
    """A naive created_at read back from SQLite still gets a UTC offset."""
    naive = datetime(2026, 12, 3, 8, 3, 44, 648554)
    with session_factory() as db:
        db.add(Todo(title="naive", created_at=naive))
        db.commit()

    created_at = client.get("/api/todos").json()[0]["created_at"]
    assert created_at == "2026-12-03T08:03:44.648554+00:00"


def test_patch_response_created_at_has_utc_offset(client) -> None:
    """PATCH response serializes created_at with a UTC offset."""
    todo_id = client.post("/api/todos", json={"title": "task"}).json()["id"]

    created_at = client.patch(
        f"/api/todos/{todo_id}", json={"completed": True}
    ).json()["created_at"]
    parsed = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    assert parsed.tzinfo is not None


# --- Finding 3: deterministic ordering --------------------------------------


def test_list_ordering_tiebreak_on_identical_created_at(client, session_factory) -> None:
    """Todos sharing a created_at are ordered by id descending."""
    same_ts = datetime(2026, 12, 3, 8, 0, 0, tzinfo=timezone.utc)
    with session_factory() as db:
        for title in ("alpha", "bravo", "charlie"):
            db.add(Todo(title=title, created_at=same_ts))
        db.commit()
        ids = [row.id for row in db.query(Todo).order_by(Todo.id).all()]

    data = client.get("/api/todos").json()
    assert [todo["id"] for todo in data] == sorted(ids, reverse=True)
    assert [todo["title"] for todo in data] == ["charlie", "bravo", "alpha"]


def test_list_ordering_tiebreak_is_stable_across_calls(client, session_factory) -> None:
    """Repeated requests return the same order for identical timestamps."""
    same_ts = datetime(2026, 12, 3, 8, 0, 0, tzinfo=timezone.utc)
    with session_factory() as db:
        for index in range(5):
            db.add(Todo(title=f"task-{index}", created_at=same_ts))
        db.commit()

    first = [todo["id"] for todo in client.get("/api/todos").json()]
    second = [todo["id"] for todo in client.get("/api/todos").json()]
    assert first == second == sorted(first, reverse=True)


def test_list_ordering_newer_timestamp_wins_over_higher_id(
    client, session_factory
) -> None:
    """created_at is the primary sort key; id only breaks ties."""
    with session_factory() as db:
        db.add(Todo(title="newer", created_at=datetime(2026, 12, 3, 9, 0, 0, tzinfo=timezone.utc)))
        db.add(Todo(title="older", created_at=datetime(2026, 12, 3, 8, 0, 0, tzinfo=timezone.utc)))
        db.commit()

    titles = [todo["title"] for todo in client.get("/api/todos").json()]
    assert titles == ["newer", "older"]


# --- Finding 6: PATCH with explicit null title ------------------------------


def test_patch_null_title_rejected(client) -> None:
    """PATCH with an explicit null title returns 422 instead of a silent no-op."""
    todo_id = client.post("/api/todos", json={"title": "task"}).json()["id"]

    response = client.patch(f"/api/todos/{todo_id}", json={"title": None})
    assert response.status_code == 422

    data = response.json()
    assert data["detail"][0]["loc"] == ["body", "title"]
    assert client.get("/api/todos").json()[0]["title"] == "task"


def test_patch_null_title_with_completed_rejected(client) -> None:
    """A null title invalidates the whole PATCH, completed included."""
    todo_id = client.post("/api/todos", json={"title": "task"}).json()["id"]

    response = client.patch(
        f"/api/todos/{todo_id}", json={"title": None, "completed": True}
    )
    assert response.status_code == 422

    assert client.get("/api/todos").json()[0]["completed"] is False


def test_patch_omitted_title_still_allowed(client) -> None:
    """Omitting title keeps working (only completed is updated)."""
    todo_id = client.post("/api/todos", json={"title": "task"}).json()["id"]

    response = client.patch(f"/api/todos/{todo_id}", json={"completed": True})
    assert response.status_code == 200

    data = response.json()
    assert data["title"] == "task"
    assert data["completed"] is True
