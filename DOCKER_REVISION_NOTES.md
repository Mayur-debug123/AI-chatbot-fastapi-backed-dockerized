# Docker Revision Notes — MMB AI Chatbot

Study notes for how this FastAPI + React app was dockerized.

---

## 1. Big picture

**Before Docker:** You run backend, frontend, and DB separately on your machine.

**After Docker:** One command starts 3 containers that talk to each other on an internal Docker network.

```
Browser
   │
   ▼
http://localhost:80  ──►  frontend container (nginx + React build)
   │                           │
   │                           │  /api/* proxied
   │                           ▼
   │                      backend container (FastAPI :8000)
   │                           │
   │                           ▼
   │                      db container (PostgreSQL :5432)
   │
http://localhost:8000  ──►  backend (optional direct access / Swagger)
```

---

## 2. Core Docker concepts (revise these)

| Term | Meaning |
|------|---------|
| **Image** | Read-only template (recipe). Example: `mmb-ai/backend:latest` |
| **Container** | Running instance of an image |
| **Dockerfile** | Text file with steps to **build** an image |
| **docker-compose.yml** | Defines **multiple** services, networks, volumes together |
| **Volume** | Persistent storage (survives container delete) |
| **Port mapping** | `"8000:8000"` = host port : container port |
| **Service name** | DNS name inside Docker network (`db`, `backend`, `frontend`) |

**Images vs containers in Docker Desktop:**
- **Images tab** → 3 images (backend, frontend, postgres)
- **Containers tab** → 1 stack `mmb-ai-chatbot` with 3 containers inside

---

## 3. Files we added

```
MMB_AI_PJ/
├── docker-compose.yml          # Orchestrates all services
├── docker-compose.dev.yml      # Optional: only db + backend (frontend local)
├── .env.example                # Env vars for Docker + app
├── .dockerignore               # Files NOT sent to Docker build
│
├── backend/
│   ├── Dockerfile
│   ├── docker-entrypoint.sh    # Runs migrations, then starts uvicorn
│   └── .dockerignore
│
└── frontend/
    ├── Dockerfile              # Multi-stage: Node build → nginx serve
    ├── nginx.conf              # Serves React + proxies /api to backend
    └── .dockerignore
```

---

## 4. docker-compose.yml (orchestration)

**Project name** (shows in Docker Desktop as one stack):

```yaml
name: mmb-ai-chatbot
```

### Service 1: `db` (PostgreSQL)

- Uses **ready-made image** `postgres:16-alpine` (no Dockerfile needed).
- **Volume** `postgres_data` → data not lost when container restarts.
- **healthcheck** → backend waits until DB is ready (`depends_on: condition: service_healthy`).
- Not exposed to host by default (only backend connects via hostname `db`).

### Service 2: `backend` (FastAPI)

- **Build** from `./backend/Dockerfile`.
- **Image name** `mmb-ai/backend:latest` (easier to find in Docker Desktop).
- **DATABASE_URL** uses hostname `db` (Docker network DNS), not `localhost`:
  ```
  postgresql://postgres:postgres@db:5432/chatbot_db
  ```
- **Volume** `uploads_data` → PDF files persist.
- **Ports** `8000:8000` → API + Swagger on host.
- **env_file** `.env` (optional) + inline `environment` for secrets/keys.

### Service 3: `frontend` (React + nginx)

- **Build** from `./frontend/Dockerfile`.
- **Build arg** `VITE_API_URL=/api` → frontend calls same origin `/api`, nginx forwards to backend.
- **Ports** `80:80` → open app at http://localhost.
- **depends_on: backend** → start order (not health-based).

### Named volumes

```yaml
volumes:
  postgres_data:   # DB files
  uploads_data:    # Uploaded PDFs
```

Delete volumes: `docker compose down -v` (wipes DB + uploads).

---

## 5. Backend Dockerfile (step by step)

```dockerfile
FROM python:3.11-slim          # Base OS + Python
WORKDIR /app
# Install system libs for psycopg2 (PostgreSQL driver)
RUN apt-get update && apt-get install -y build-essential libpq-dev ...
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY alembic.ini, alembic/, app/   # App code only (not venv, not .env)
COPY docker-entrypoint.sh /docker-entrypoint.sh
RUN sed -i 's/\r$//' ...           # Fix Windows CRLF line endings (important!)
ENTRYPOINT ["/docker-entrypoint.sh"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Why `--host 0.0.0.0`?**  
Inside container, `127.0.0.1` only listens inside the container. `0.0.0.0` allows nginx/other containers to reach FastAPI.

**entrypoint.sh does:**
1. `alembic upgrade head` — create/update tables in PostgreSQL
2. `exec "$@"` — run CMD (uvicorn)

---

## 6. Frontend Dockerfile (multi-stage build)

**Stage 1 — build (Node):**
```dockerfile
FROM node:20-alpine AS build
COPY package.json → npm ci → COPY source → npm run build
ARG VITE_API_URL=/api
```
Produces static files in `/app/dist`.

**Stage 2 — run (nginx):**
```dockerfile
FROM nginx:alpine
COPY nginx.conf → proxy config
COPY --from=build /app/dist → html files
```
Final image is **small** (~90MB) — no Node in production image, only nginx + static files.

**Why multi-stage?** Build tools stay in stage 1; final image only has what you need to serve.

---

## 7. nginx.conf (the glue)

| URL path | nginx does |
|----------|------------|
| `/` | Serve React `index.html` (SPA: `try_files` → fallback to index.html) |
| `/api/...` | **Reverse proxy** to `http://backend:8000/...` |

`backend` = Docker Compose **service name** (hostname on internal network).

Example:
- Browser: `GET http://localhost/api/auth/me`
- nginx strips `/api` and forwards to `http://backend:8000/auth/me`

**client_max_body_size 25M** → allows PDF uploads.

---

## 8. Environment variables

| Variable | Where | Purpose |
|----------|--------|---------|
| `POSTGRES_USER/PASSWORD/DB` | compose → db | DB credentials |
| `DATABASE_URL` | compose → backend | SQLAlchemy connection (host = `db`) |
| `SECRET_KEY` | .env → backend | JWT signing |
| `OPENAI_API_KEY` | .env → backend | LLM + embeddings |
| `CORS_ORIGINS` | compose → backend | Allow browser origin (localhost) |
| `UPLOAD_DIR=/app/uploads` | compose → backend | PDF storage path in container |
| `VITE_API_URL=/api` | build-time frontend | API base URL in React |

**Local dev** used SQLite; **Docker** uses PostgreSQL (production-style).

---

## 9. .dockerignore (why it matters)

Excludes from build context:
- `node_modules`, `venv` → faster build, smaller context
- `.env` → secrets not baked into image
- `chatbot.db` → local SQLite not needed in container

---

## 10. Commands to remember

```bash
# From project root (where docker-compose.yml is)

docker compose up --build -d    # Build images + start all (background)
docker compose up -d            # Start without rebuild
docker compose down             # Stop containers (keep volumes)
docker compose down -v          # Stop + DELETE volumes (fresh DB)
docker compose ps               # Status of services
docker compose logs -f backend  # Follow backend logs
docker compose restart backend  # After changing .env
```

**URLs after start:**
- App: http://localhost
- API docs: http://localhost:8000/docs

---

## 11. Problems we hit (exam-style)

| Problem | Cause | Fix |
|---------|--------|-----|
| `exec /docker-entrypoint.sh: no such file` | Windows CRLF (`\r\n`) in shell script | `sed -i 's/\r$//'` in Dockerfile + `.gitattributes` eol=lf |
| Backend restart loop | Same as above | Rebuild backend image |
| Images named `mmb_ai_pj-*` | Compose default = folder name | Set `image: mmb-ai/backend:latest` + `name: mmb-ai-chatbot` |
| Frontend can't reach API | Wrong API URL | Build with `VITE_API_URL=/api` + nginx proxy |
| Backend starts before DB | Race condition | `depends_on` + `healthcheck` on postgres |
| Chat fails | Missing key | Set `OPENAI_API_KEY` in `.env`, restart backend |

---

## 12. Image vs container vs stack (quick quiz)

1. **How many images for this project?**  
   → 3 used: `mmb-ai/backend`, `mmb-ai/frontend`, `postgres:16-alpine`

2. **How many containers when running?**  
   → 3: `mmb-backend`, `mmb-frontend`, `mmb-db`

3. **Why one stack in Docker Desktop?**  
   → `name: mmb-ai-chatbot` groups compose services

4. **Why localhost works for browser but backend uses `db`?**  
   → Browser is on **host**; containers use **Docker network** hostnames

5. **Why not put React and FastAPI in one container?**  
   → Separation of concerns, independent scaling/rebuild, standard pattern (static + API)

---

## 13. Flow: from `docker compose up` to working app

1. Docker builds backend & frontend images (if needed).
2. Creates network + volumes.
3. Starts `mmb-db` → healthcheck passes.
4. Starts `mmb-backend` → entrypoint runs Alembic → uvicorn on :8000.
5. Starts `mmb-frontend` → nginx on :80.
6. User opens http://localhost → nginx serves React.
7. Login → browser POST `/api/auth/login` → nginx → backend → PostgreSQL.
8. Chat → `/api/chat/` → LangGraph + OpenAI.

---

## 14. Optional: dev compose

`docker-compose.dev.yml` = only **db + backend** in Docker; run frontend with `npm run dev` on port 5173 (Vite proxy to :8000).

---

*Keep this file with the project for revision. Update if you change ports, service names, or add Redis/S3 later.*
