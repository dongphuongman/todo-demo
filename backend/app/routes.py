"""API route handlers, mounted under the ``/api`` prefix in ``main.py``."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import HealthResponse, TodoCreate, TodoResponse, TodoUpdate

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Liveness check endpoint."""
    return HealthResponse(status="ok")


@router.get("/todos", response_model=list[TodoResponse])
def list_todos(db: Session = Depends(get_db)) -> list[TodoResponse]:
    """List all todos, newest first."""
    return crud.get_all_todos(db)


@router.post("/todos", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate, db: Session = Depends(get_db)) -> TodoResponse:
    """Create a new todo."""
    return crud.create_todo(db, todo)


@router.patch("/todos/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, todo: TodoUpdate, db: Session = Depends(get_db)) -> TodoResponse:
    """Update a todo's title and/or completed status. 404 if it does not exist."""
    updated = crud.update_todo(db, todo_id, todo)
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return updated


@router.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int, db: Session = Depends(get_db)) -> None:
    """Delete a todo. 404 if it does not exist."""
    deleted = crud.delete_todo(db, todo_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
