import { useCallback, useEffect, useState } from "react";
import {
  ApiError,
  createTodo,
  deleteTodo,
  getTodos,
  updateTodo,
  type Todo,
} from "./api/todos";
import { TodoForm } from "./components/TodoForm";
import { TodoList } from "./components/TodoList";

type LoadState = "loading" | "ready" | "error";

function errorMessage(err: unknown): string {
  if (err instanceof ApiError) return err.message;
  if (err instanceof Error) return err.message;
  return "Đã xảy ra lỗi không xác định.";
}

export default function App() {
  const [todos, setTodos] = useState<Todo[]>([]);
  const [loadState, setLoadState] = useState<LoadState>("loading");
  const [loadError, setLoadError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const loadTodos = useCallback(async (signal?: AbortSignal) => {
    setLoadState("loading");
    setLoadError(null);
    setActionError(null);
    try {
      const data = await getTodos(signal);
      setTodos(data);
      setLoadState("ready");
    } catch (err) {
      // Abort có chủ đích (unmount / re-run effect) — không phải lỗi.
      if (err instanceof DOMException && err.name === "AbortError") {
        return;
      }
      console.error(err);
      setLoadError(errorMessage(err));
      setLoadState("error");
    }
  }, []);

  useEffect(() => {
    const ac = new AbortController();
    void loadTodos(ac.signal);
    return () => ac.abort();
  }, [loadTodos]);

  async function handleCreate(title: string) {
    setActionError(null);
    try {
      const created = await createTodo({ title });
      // Backend trả danh sách mới nhất trước, nên thêm vào đầu.
      setTodos((prev) => [created, ...prev]);
    } catch (err) {
      setActionError(errorMessage(err));
      throw err;
    }
  }

  async function handleToggleCompleted(id: number, completed: boolean) {
    setActionError(null);
    try {
      const updated = await updateTodo(id, { completed });
      setTodos((prev) => prev.map((t) => (t.id === id ? updated : t)));
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) {
        // Todo đã bị xóa ở nơi khác — đồng bộ lại local state.
        setTodos((prev) => prev.filter((t) => t.id !== id));
      }
      setActionError(errorMessage(err));
    }
  }

  async function handleDelete(id: number) {
    setActionError(null);
    try {
      await deleteTodo(id);
      setTodos((prev) => prev.filter((t) => t.id !== id));
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) {
        setTodos((prev) => prev.filter((t) => t.id !== id));
        return;
      }
      setActionError(errorMessage(err));
    }
  }

  const remaining = todos.filter((t) => !t.completed).length;

  return (
    <main className="app">
      <header className="app__header">
        <h1 className="app__title">Todo</h1>
        {loadState === "ready" && todos.length > 0 && (
          <p className="app__summary">
            {remaining} / {todos.length} việc chưa xong
          </p>
        )}
      </header>

      <TodoForm onSubmit={handleCreate} disabled={loadState !== "ready"} />

      {actionError && (
        <p className="app__error" role="alert">
          {actionError}
        </p>
      )}

      {loadState === "loading" && (
        <p className="app__status" role="status">
          Đang tải…
        </p>
      )}

      {loadState === "error" && (
        <div className="app__error-panel" role="alert">
          <p>Không tải được danh sách. {loadError}</p>
          <button
            className="app__retry"
            type="button"
            onClick={() => void loadTodos()}
          >
            Thử lại
          </button>
        </div>
      )}

      {loadState === "ready" && (
        <TodoList
          todos={todos}
          onToggleCompleted={handleToggleCompleted}
          onDelete={handleDelete}
        />
      )}
    </main>
  );
}
