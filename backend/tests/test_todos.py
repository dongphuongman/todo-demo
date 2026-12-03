"""Tests for the /api/todos CRUD endpoints."""

from __future__ import annotations


def test_health(client) -> None:
    """GET /api/health returns status ok."""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_todos_empty(client) -> None:
    """An empty database returns an empty list."""
    response = client.get("/api/todos")
    assert response.status_code == 200
    assert response.json() == []


def test_create_todo(client) -> None:
    """POST /api/todos returns 201 with the created todo."""
    response = client.post("/api/todos", json={"title": "Buy milk"})
    assert response.status_code == 201

    data = response.json()
    assert data["title"] == "Buy milk"
    assert data["completed"] is False
    assert isinstance(data["id"], int)
    assert data["created_at"]


def test_create_todo_persists(client) -> None:
    """A created todo shows up in the list endpoint."""
    client.post("/api/todos", json={"title": "Task A"})
    response = client.get("/api/todos")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Task A"


def test_list_todos_newest_first(client) -> None:
    """Todos are returned in descending creation order."""
    for title in ("first", "second", "third"):
        assert client.post("/api/todos", json={"title": title}).status_code == 201

    data = client.get("/api/todos").json()
    titles = [todo["title"] for todo in data]
    assert titles == ["third", "second", "first"]


def test_patch_title(client) -> None:
    """PATCH updates the title only."""
    todo_id = client.post("/api/todos", json={"title": "old"}).json()["id"]

    response = client.patch(f"/api/todos/{todo_id}", json={"title": "new"})
    assert response.status_code == 200

    data = response.json()
    assert data["title"] == "new"
    assert data["completed"] is False


def test_patch_completed(client) -> None:
    """PATCH updates the completed flag only."""
    todo_id = client.post("/api/todos", json={"title": "task"}).json()["id"]

    response = client.patch(f"/api/todos/{todo_id}", json={"completed": True})
    assert response.status_code == 200

    data = response.json()
    assert data["completed"] is True
    assert data["title"] == "task"


def test_patch_both_fields(client) -> None:
    """PATCH updates title and completed together."""
    todo_id = client.post("/api/todos", json={"title": "task"}).json()["id"]

    response = client.patch(
        f"/api/todos/{todo_id}", json={"title": "renamed", "completed": True}
    )
    assert response.status_code == 200

    data = response.json()
    assert data["title"] == "renamed"
    assert data["completed"] is True


def test_patch_empty_body_is_noop(client) -> None:
    """An empty PATCH body leaves the todo unchanged."""
    created = client.post("/api/todos", json={"title": "task"}).json()

    response = client.patch(f"/api/todos/{created['id']}", json={})
    assert response.status_code == 200

    data = response.json()
    assert data["title"] == "task"
    assert data["completed"] is False


def test_patch_not_found(client) -> None:
    """PATCH on a missing id returns 404."""
    response = client.patch("/api/todos/9999", json={"completed": True})
    assert response.status_code == 404
    assert response.json()["detail"] == "Todo not found"


def test_delete_todo(client) -> None:
    """DELETE returns 204 and removes the todo."""
    todo_id = client.post("/api/todos", json={"title": "task"}).json()["id"]

    response = client.delete(f"/api/todos/{todo_id}")
    assert response.status_code == 204
    assert response.content == b""

    assert client.get("/api/todos").json() == []


def test_delete_not_found(client) -> None:
    """DELETE on a missing id returns 404."""
    response = client.delete("/api/todos/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Todo not found"


def test_delete_twice_returns_404(client) -> None:
    """Deleting the same todo twice returns 404 the second time."""
    todo_id = client.post("/api/todos", json={"title": "task"}).json()["id"]

    assert client.delete(f"/api/todos/{todo_id}").status_code == 204
    assert client.delete(f"/api/todos/{todo_id}").status_code == 404


def test_full_crud_flow(client) -> None:
    """Create, update, list and delete work end to end."""
    created = client.post("/api/todos", json={"title": "walk the dog"}).json()
    todo_id = created["id"]

    client.patch(f"/api/todos/{todo_id}", json={"completed": True})

    listed = client.get("/api/todos").json()
    assert len(listed) == 1
    assert listed[0]["completed"] is True

    assert client.delete(f"/api/todos/{todo_id}").status_code == 204
    assert client.get("/api/todos").json() == []
