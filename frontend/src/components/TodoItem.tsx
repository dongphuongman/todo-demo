import { type ChangeEvent, useState } from "react";
import { type Todo } from "../api/todos";

interface TodoItemProps {
  todo: Todo;
  onToggleCompleted: (id: number, completed: boolean) => Promise<void>;
  onDelete: (id: number) => Promise<void>;
  disabled?: boolean;
}

export function TodoItem({
  todo,
  onToggleCompleted,
  onDelete,
  disabled = false,
}: TodoItemProps) {
  const [deleting, setDeleting] = useState(false);
  const [toggling, setToggling] = useState(false);

  const isBusy = deleting || toggling || disabled;

  async function handleToggle(event: ChangeEvent<HTMLInputElement>) {
    const newCompleted = event.target.checked;
    setToggling(true);
    try {
      await onToggleCompleted(todo.id, newCompleted);
    } finally {
      setToggling(false);
    }
  }

  async function handleDelete() {
    if (!window.confirm(`Xóa "${todo.title}"?`)) {
      return;
    }
    setDeleting(true);
    try {
      await onDelete(todo.id);
    } finally {
      setDeleting(false);
    }
  }

  return (
    <li className="todo-item">
      <div className="todo-item__content">
        <input
          className="todo-item__checkbox"
          type="checkbox"
          checked={todo.completed}
          onChange={handleToggle}
          disabled={isBusy}
          aria-label={`${todo.completed ? "Bỏ hoàn thành" : "Hoàn thành"}: ${todo.title}`}
        />
        <span
          className={`todo-item__title ${
            todo.completed ? "todo-item__title--done" : ""
          }`}
        >
          {todo.title}
        </span>
      </div>
      <button
        className="todo-item__delete"
        type="button"
        onClick={handleDelete}
        disabled={isBusy}
        aria-label={`Xóa: ${todo.title}`}
      >
        {deleting ? "Đang xóa…" : "Xóa"}
      </button>
    </li>
  );
}
