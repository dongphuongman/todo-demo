# Todo Demo — Spec

Ứng dụng todo đơn giản: FastAPI backend + React frontend.

## Cấu trúc
```
todo-demo/
  backend/   # FastAPI + SQLite
  frontend/  # React (Vite)
```

## Backend (FastAPI)
- Python 3.12, FastAPI, SQLAlchemy, SQLite file `todos.db` (đường dẫn cấu hình qua env `DATABASE_URL`, mặc định `sqlite:///./todos.db`).
- Model Todo: `id: int`, `title: str` (bắt buộc, 1..200 ký tự), `completed: bool` (mặc định false), `created_at: datetime`.
- Endpoints (prefix `/api`):
  - `GET /api/todos` — danh sách, mới nhất trước.
  - `POST /api/todos` — body `{title}`, trả 201.
  - `PATCH /api/todos/{id}` — cập nhật `title` và/hoặc `completed`, 404 nếu không có.
  - `DELETE /api/todos/{id}` — 204, 404 nếu không có.
  - `GET /api/health` — `{"status": "ok"}`.
- CORS cho `http://localhost:5173`.
- Validation lỗi trả 422 (mặc định FastAPI).
- Unit test bằng pytest + httpx/TestClient, DB test riêng (in-memory hoặc tmp file).
- Chạy: `uvicorn app.main:app --reload --port 8000`.

## Frontend (React + Vite)
- Vite + React (JavaScript hoặc TypeScript đều được), không cần thư viện UI nặng.
- Chức năng: liệt kê todo, thêm todo, toggle completed, xóa todo. Hiện trạng thái loading/error cơ bản.
- Gọi API qua base `/api`, dev dùng Vite proxy sang `http://localhost:8000`.
- Responsive cơ bản, nút/ô input có label/aria hợp lý.

## Acceptance
- `pytest` pass toàn bộ ở backend.
- Frontend build được (`npm run build`) và hoạt động với backend chạy local.
- README ở gốc repo: cách chạy backend, frontend, test.
