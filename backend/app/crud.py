"""CRUD (Create, Read, Update, Delete) operations."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import Todo
from app.schemas import TodoCreate, TodoUpdate


def get_all_todos(db: Session) -> list[Todo]:
    """
    Retrieve all todos, ordered by creation date (newest first).

    When ``created_at`` is identical, sort by id (descending) to ensure
    deterministic ordering.

    Args:
        db: SQLAlchemy session.

    Returns:
        List of Todo records.
    """
    return db.query(Todo).order_by(Todo.created_at.desc(), Todo.id.desc()).all()


def get_todo_by_id(db: Session, todo_id: int) -> Todo | None:
    """
    Retrieve a single todo by id.

    Args:
        db: SQLAlchemy session.
        todo_id: The todo id.

    Returns:
        The Todo record or None if not found.
    """
    return db.query(Todo).filter(Todo.id == todo_id).first()


def create_todo(db: Session, todo: TodoCreate) -> Todo:
    """
    Create a new todo.

    Args:
        db: SQLAlchemy session.
        todo: TodoCreate schema with title.

    Returns:
        The created Todo record (committed to DB).
    """
    db_todo = Todo(title=todo.title)
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo


def update_todo(db: Session, todo_id: int, todo: TodoUpdate) -> Todo | None:
    """
    Update title and/or completed status of a todo.

    Args:
        db: SQLAlchemy session.
        todo_id: The todo id.
        todo: TodoUpdate schema with optional title and completed.

    Returns:
        The updated Todo record or None if not found.
    """
    db_todo = get_todo_by_id(db, todo_id)
    if not db_todo:
        return None

    # exclude_unset: only apply fields the client actually sent. Combined
    # with TodoUpdate's title validator (which rejects an explicit null),
    # this means a field that's omitted is left untouched, while a field
    # explicitly set to an invalid value (e.g. null title) is rejected at
    # the schema level before reaching here.
    updates = todo.model_dump(exclude_unset=True)
    if "title" in updates:
        db_todo.title = updates["title"]
    if updates.get("completed") is not None:
        db_todo.completed = updates["completed"]

    db.commit()
    db.refresh(db_todo)
    return db_todo


def delete_todo(db: Session, todo_id: int) -> bool:
    """
    Delete a todo by id.

    Args:
        db: SQLAlchemy session.
        todo_id: The todo id.

    Returns:
        True if deleted, False if not found.
    """
    db_todo = get_todo_by_id(db, todo_id)
    if not db_todo:
        return False

    db.delete(db_todo)
    db.commit()
    return True
