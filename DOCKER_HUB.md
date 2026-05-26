# Push images to Docker Hub (Docker Registry)

This guide explains how **you** publish images and how **others** run your app without building locally.

---

## What gets published

| Image | Description |
|-------|-------------|
| `{username}/mmb-ai-backend:latest` | FastAPI + LangGraph |
| `{username}/mmb-ai-frontend:latest` | React build + nginx |
| `postgres:16-alpine` | Official Postgres (not yours; pulled automatically) |

**Never** commit `.env` or API keys into images. Users bring their own `OPENAI_API_KEY` at runtime.

---

## Part 1 — You publish (one-time setup)

### 1. Create a Docker Hub account

https://hub.docker.com/signup

Remember your **username** (e.g. `johndoe`).

### 2. Login on your PC

```bash
docker login
```

Enter Hub username and password (or access token).

### 3. Set username in `.env`

In project root `.env`:

```env
DOCKER_USERNAME=your-dockerhub-username
IMAGE_TAG=latest
```

### 4. Build and push

**Windows (PowerShell):**

```powershell
cd c:\Users\Admin\OneDrive\Desktop\MMB_AI_PJ
$env:DOCKER_USERNAME = "your-dockerhub-username"
.\scripts\publish-docker.ps1
```

**Or manually:**

```bash
docker compose build
docker compose push
```

**Linux/Mac:**

```bash
export DOCKER_USERNAME=your-dockerhub-username
chmod +x scripts/publish-docker.sh
./scripts/publish-docker.sh
```

### 5. Make repos public (Docker Hub website)

1. Go to https://hub.docker.com/repositories
2. Open `mmb-ai-backend` and `mmb-ai-frontend` (created on first push)
3. **Settings → Visibility → Public** (so anyone can `docker pull` without login)

### 6. Push a version tag (optional)

```powershell
$env:DOCKER_USERNAME = "your-dockerhub-username"
$env:IMAGE_TAG = "1.0.0"
docker compose build
docker compose push
```

---

## Part 2 — Anyone else runs your images

They need: Docker Desktop, your Hub username, and their own `.env` (especially `OPENAI_API_KEY`).

### 1. Clone your project (or copy these files)

- `docker-compose.pull.yml`
- `.env.example`

### 2. Configure `.env`

```env
DOCKER_USERNAME=your-dockerhub-username
IMAGE_TAG=latest

SECRET_KEY=their-own-secret
OPENAI_API_KEY=sk-their-key
POSTGRES_PASSWORD=choose-a-password
```

### 3. Pull and run

```bash
docker compose -f docker-compose.pull.yml pull
docker compose -f docker-compose.pull.yml up -d
```

Open **http://localhost**

### Pull without compose (manual)

```bash
docker pull your-dockerhub-username/mmb-ai-backend:latest
docker pull your-dockerhub-username/mmb-ai-frontend:latest
```

---

## How image names connect to compose files

**`docker-compose.yml`** (developers — build + run):

```yaml
image: ${DOCKER_USERNAME}/mmb-ai-backend:${IMAGE_TAG:-latest}
build: ./backend
```

- `docker compose build` → builds and tags with your Hub name  
- `docker compose push` → uploads to Docker Hub  

**`docker-compose.pull.yml`** (users — pull only, no `build:`):

```yaml
image: ${DOCKER_USERNAME}/mmb-ai-backend:${IMAGE_TAG:-latest}
pull_policy: always
```

- `docker compose pull` → downloads from Hub  
- `docker compose up` → runs pre-built images  

---

## GitHub Container Registry (alternative)

Same idea, different registry prefix:

```bash
docker tag youruser/mmb-ai-backend:latest ghcr.io/youruser/mmb-ai-backend:latest
docker push ghcr.io/youruser/mmb-ai-backend:latest
```

Users set `image: ghcr.io/youruser/mmb-ai-backend:latest` in compose.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `denied: requested access` | Run `docker login` |
| `repository does not exist` | Push once; repo auto-creates on Hub |
| Others get `pull access denied` | Make repo **Public** on Docker Hub |
| Push very slow | Backend image is ~1GB (ML deps); normal first time |
| Wrong image runs | Check `DOCKER_USERNAME` in `.env` matches publisher |

---

## Quick reference

| Action | Command |
|--------|---------|
| Login | `docker login` |
| Build | `docker compose build` |
| Push | `docker compose push` |
| Pull (users) | `docker compose -f docker-compose.pull.yml pull` |
| Run (users) | `docker compose -f docker-compose.pull.yml up -d` |
