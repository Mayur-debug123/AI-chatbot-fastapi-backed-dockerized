# MMB AI Chatbot — Run with Docker (no build needed)

Publisher: **mayurmb13** on Docker Hub

## Requirements

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running (Windows/Mac)

## Steps

### 1. Install Docker Desktop

Download, install, open it, wait until it says "Docker is running".

### 2. Create your `.env` file

Copy `.env.example` to `.env` (same folder as this file).

**Windows:**

```
copy .env.example .env
```

Edit `.env` and set **your own**:

- `OPENAI_API_KEY` — from https://platform.openai.com/api-keys
- `SECRET_KEY` — any long random string (e.g. 32+ characters)

Do **not** change `DOCKER_USERNAME` unless the publisher gives you a different username.

### 3. Download and start the app

Open PowerShell or Terminal **in this folder** and run:

```
docker compose -f docker-compose.pull.yml pull
docker compose -f docker-compose.pull.yml up -d
```

First run downloads images (may take 10–20 minutes on slow internet).

### 4. Open the app

- **Website:** http://localhost
- **API docs:** http://localhost:8000/docs

Register a new account, then use the chat.

### 5. Stop the app

```
docker compose -f docker-compose.pull.yml down
```

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `docker` not recognized | Install Docker Desktop, restart terminal |
| Login/register fails | Check `OPENAI_API_KEY` in `.env`, run `docker compose -f docker-compose.pull.yml restart backend` |
| Port 80 in use | In `.env` set `FRONTEND_PORT=8080`, open http://localhost:8080 |
| Pull denied | Ask publisher to make Docker Hub repos **Public** |

---

## Files in this package

- `docker-compose.pull.yml` — starts database + backend + frontend
- `.env.example` — template for your secrets
- `RUN.md` — this guide

You do **not** need Python, Node.js, or the full source code.
