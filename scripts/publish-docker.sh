#!/usr/bin/env sh
# Publish backend + frontend images to Docker Hub
# Usage:
#   export DOCKER_USERNAME=your-dockerhub-username
#   ./scripts/publish-docker.sh
# Optional: export IMAGE_TAG=1.0.0

set -e

if [ -z "$DOCKER_USERNAME" ]; then
  echo "Set your Docker Hub username first:"
  echo '  export DOCKER_USERNAME=your-dockerhub-username'
  exit 1
fi

TAG="${IMAGE_TAG:-latest}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cd "$ROOT"
echo "Building images as ${DOCKER_USERNAME}/mmb-ai-*:${TAG} ..."
docker compose build

echo "Pushing to Docker Hub (login required: docker login) ..."
docker compose push

echo ""
echo "Published:"
echo "  docker.io/${DOCKER_USERNAME}/mmb-ai-backend:${TAG}"
echo "  docker.io/${DOCKER_USERNAME}/mmb-ai-frontend:${TAG}"
echo ""
echo "Others can run:"
echo "  DOCKER_USERNAME=${DOCKER_USERNAME} docker compose -f docker-compose.pull.yml up -d"
