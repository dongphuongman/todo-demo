"""Tests for request validation and error handling."""

from __future__ import annotations


def test_create_todo_missing_title(client) -> None:
    """POST without title returns 422."""
    response = client.post("/api/todos", json={})
    assert response.status_code == 422

    data = response.json()
    assert "detail" in data
    assert len(data["detail"]) > 0
    assert data["detail"][0]["type"] == "missing"
    assert data["detail"][0]["loc"] == ["body", "title"]


def test_create_todo_title_too_short(client) -> None:
    """Title with 0 characters fails validation.

    The whitespace validator (mode="before") runs ahead of the min_length
    constraint, so an empty title surfaces as ``value_error`` rather than
    ``string_too_short``; either way the request is rejected with 422.
    """
    response = client.post("/api/todos", json={"title": ""})
    assert response.status_code == 422

    data = response.json()
    assert "detail" in data
    assert len(data["detail"]) > 0
    assert data["detail"][0]["type"] in ("value_error", "string_too_short")
    assert data["detail"][0]["loc"] == ["body", "title"]


def test_create_todo_title_too_long(client) -> None:
    """Title with 201+ characters fails validation."""
    response = client.post("/api/todos", json={"title": "x" * 201})
    assert response.status_code == 422

    data = response.json()
    assert "detail" in data
    assert len(data["detail"]) > 0
    assert data["detail"][0]["type"] == "string_too_long"


def test_create_todo_title_max_length_valid(client) -> None:
    """Title with exactly 200 characters is valid."""
    response = client.post("/api/todos", json={"title": "x" * 200})
    assert response.status_code == 201
    assert response.json()["title"] == "x" * 200


def test_create_todo_title_min_length_valid(client) -> None:
    """Title with 1 character is valid."""
    response = client.post("/api/todos", json={"title": "x"})
    assert response.status_code == 201
    assert response.json()["title"] == "x"


def test_patch_title_too_short(client) -> None:
    """PATCH with empty title fails validation."""
    todo_id = client.post("/api/todos", json={"title": "task"}).json()["id"]

    response = client.patch(f"/api/todos/{todo_id}", json={"title": ""})
    assert response.status_code == 422


def test_patch_title_too_long(client) -> None:
    """PATCH with 201+ character title fails validation."""
    todo_id = client.post("/api/todos", json={"title": "task"}).json()["id"]

    response = client.patch(f"/api/todos/{todo_id}", json={"title": "x" * 201})
    assert response.status_code == 422


def test_patch_completed_wrong_type(client) -> None:
    """PATCH with a value that cannot be coerced to bool fails validation."""
    todo_id = client.post("/api/todos", json={"title": "task"}).json()["id"]

    response = client.patch(f"/api/todos/{todo_id}", json={"completed": "not-a-bool"})
    assert response.status_code == 422

    data = response.json()
    assert data["detail"][0]["loc"] == ["body", "completed"]
