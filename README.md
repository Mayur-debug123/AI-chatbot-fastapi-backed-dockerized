# MMB AI — Production Chatbot (FastAPI + React)

JWT-authenticated multi-thread AI chat with LangGraph, PDF RAG, PostgreSQL/SQLite, and user-scoped conversations.

## Project structure

```
MMB_AI_PJ/
├── backend/                 # FastAPI API
│   ├── app/
│   │   ├── main.py
│   │   ├── core/            # config, security, database, llm
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic request/response
│   │   ├── services/        # business logic
│   │   ├── routes/          # API endpoints
│   │   ├── graph/           # LangGraph agent
│   │   ├── tools/           # calculator, stock, search, RAG
│   │   ├── db/              # LangGraph checkpointer
│   │   ├── dependencies/    # JWT auth dependency
│   │   └── utils/
│   ├── uploads/
│   ├── alembic/
│   ├── requirements.txt
│   └── .env.example
│
└── frontend/                # React (JavaScript) + Vite + Zustand
    └── src/
        ├── api/
        ├── components/
        ├── store/             # Zustand (auth + chat state)
        ├── pages/
        └── styles/
```

## Security flow

1. **Register** → **Login** → receive JWT `access_token`
2. All protected routes require `Authorization: Bearer <token>`
3. **Conversations** are scoped by `user_id`
4. **Chat** and **PDF upload** verify `thread_id` belongs to the current user (403 if not)
5. Passwords hashed with bcrypt; tokens signed with HS256

## Quick start

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env         # set OPENAI_API_KEY, SECRET_KEY
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Optional migrations:

```bash
alembic upgrade head
```

PostgreSQL: set `DATABASE_URL=postgresql://user:pass@localhost:5432/chatbot_db` in `.env`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — API is proxied to `http://127.0.0.1:8000` via `/api`.

## Docker (recommended for production)

Runs **PostgreSQL**, **FastAPI backend**, and **React frontend** (nginx) together.

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

### Steps

1. Copy environment file at project root:

```bash
copy .env.example .env
```

2. Edit `.env` and set at minimum:

- `SECRET_KEY` — long random string
- `OPENAI_API_KEY` — your OpenAI key

3. Build and start all services:

```bash
docker compose up --build
```

4. Open the app:

| Service   | URL |
|-----------|-----|
| Frontend  | http://localhost |
| Backend   | http://localhost:8000 |
| API docs  | http://localhost:8000/docs |

### Publish images to Docker Hub

So others can run without building locally. Full guide: **[DOCKER_HUB.md](DOCKER_HUB.md)**

```powershell
docker login
$env:DOCKER_USERNAME = "your-dockerhub-username"
.\scripts\publish-docker.ps1
```

Others run with:

```bash
# set DOCKER_USERNAME in .env to your Hub username
docker compose -f docker-compose.pull.yml pull
docker compose -f docker-compose.pull.yml up -d
```

### Useful commands

```bash
# Run in background
docker compose up --build -d

# View logs
docker compose logs -f

# Stop everything
docker compose down

# Stop and remove database volume (fresh start)
docker compose down -v
```

### Docker architecture

```
Browser → frontend (nginx:80)
              ├── /        → React static files
              └── /api/*   → backend:8000 (FastAPI)
backend → PostgreSQL (db:5432)
uploads → Docker volume (uploads_data)
```

## API endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/register` | No | Create user |
| POST | `/auth/login` | No | Get JWT |
| GET | `/auth/me` | Yes | Current user |
| POST | `/conversations/` | Yes | New thread |
| GET | `/conversations/` | Yes | List user's chats |
| GET | `/conversations/{thread_id}/messages` | Yes | Message history |
| POST | `/chat/` | Yes | Send message (ownership check) |
| POST | `/pdf/upload` | Yes | Upload PDF to owned thread |
| GET | `/pdf/{thread_id}` | Yes | List documents |

## Environment variables

See `backend/.env.example`:

- `DATABASE_URL` — SQLite (default) or PostgreSQL
- `SECRET_KEY` — JWT signing key
- `OPENAI_API_KEY` — required for chat and RAG embeddings
- `ALPHA_VANTAGE_API_KEY` — optional, for stock tool
- `CORS_ORIGINS` — frontend URL(s)

## Production notes

- Change `SECRET_KEY` and use PostgreSQL in production
- Vector store is in-memory per process; use Redis/Postgres checkpointer + vector DB for scale
- Add refresh tokens, rate limiting, S3 uploads, and streaming as next steps
