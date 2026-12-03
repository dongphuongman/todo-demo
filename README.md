# Todo Demo

Ứng dụng todo đơn giản: backend FastAPI + SQLite, frontend React (Vite).

## Cấu trúc thư mục

```
todo-demo/
  backend/   # FastAPI + SQLAlchemy + SQLite
    app/
    tests/
  frontend/  # React (Vite)
    src/
  SPEC.md
  README.md
```

## Chạy backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API docs (Swagger UI): http://localhost:8000/docs

## Chạy frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend dev server (Vite) proxy các request `/api` sang `http://localhost:8000`, nên cần backend đang chạy song song.

## Chạy test backend

```bash
cd backend
pytest
```

## Cấu hình

- `DATABASE_URL` (backend): connection string SQLAlchemy, mặc định `sqlite:///./todos.db`.
- `ALLOWED_ORIGINS` (backend): danh sách origin CORS được phép, phân tách bởi dấu phẩy, mặc định `http://localhost:5173`.
