// API client cho resource Todo. Base URL luôn là "/api" — Vite dev proxy
// forward sang backend (http://localhost:8000), nên không hard-code host ở đây.
const BASE_URL = "/api";

export interface Todo {
  id: number;
  title: string;
  completed: boolean;
  created_at: string;
}

export interface CreateTodoInput {
  title: string;
}

export interface UpdateTodoInput {
  title?: string;
  completed?: boolean;
}

/** Lỗi API, giữ lại status code và payload lỗi (nếu có) từ backend. */
export class ApiError extends Error {
  readonly status: number;
  readonly detail: unknown;

  constructor(message: string, status: number, detail: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
  }
}

async function request<T>(
  path: string,
  init?: RequestInit,
  signal?: AbortSignal,
): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      ...init,
      ...(init?.body ? { headers: { "Content-Type": "application/json" } } : {}),
      signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      throw err;
    }
    throw new ApiError("Không thể kết nối tới server.", 0, null);
  }

  if (!response.ok) {
    let detail: unknown = null;
    try {
      detail = await response.json();
    } catch {
      // body trống hoặc không phải JSON, bỏ qua
    }
    const message =
      (typeof detail === "object" &&
        detail !== null &&
        "detail" in detail &&
        typeof (detail as { detail?: unknown }).detail === "string" &&
        (detail as { detail: string }).detail) ||
      `Yêu cầu thất bại (${response.status}).`;
    throw new ApiError(message, response.status, detail);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export function getTodos(signal?: AbortSignal): Promise<Todo[]> {
  return request<Todo[]>("/todos", undefined, signal);
}

export function createTodo(input: CreateTodoInput): Promise<Todo> {
  return request<Todo>("/todos", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export function updateTodo(id: number, input: UpdateTodoInput): Promise<Todo> {
  return request<Todo>(`/todos/${id}`, {
    method: "PATCH",
    body: JSON.stringify(input),
  });
}

export function deleteTodo(id: number): Promise<void> {
  return request<void>(`/todos/${id}`, { method: "DELETE" });
}
