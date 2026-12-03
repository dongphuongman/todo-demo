import { type Todo } from "../api/todos";
import { TodoItem } from "./TodoItem";

interface TodoListProps {
  todos: Todo[];
  onToggleCompleted: (id: number, completed: boolean) => Promise<void>;
  onDelete: (id: number) => Promise<void>;
}

export function TodoList({ todos, onToggleCompleted, onDelete }: TodoListProps) {
  if (todos.length === 0) {
    return <p className="todo-list__empty">Chưa có công việc nào. Thêm một việc mới ở trên.</p>;
  }

  return (
    <ul className="todo-list" aria-label="Danh sách công việc">
      {todos.map((todo) => (
        <TodoItem
          key={todo.id}
          todo={todo}
          onToggleCompleted={onToggleCompleted}
          onDelete={onDelete}
        />
      ))}
    </ul>
  );
}
