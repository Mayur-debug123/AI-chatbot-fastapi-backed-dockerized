# Publish backend + frontend images to Docker Hub
# Usage:
#   $env:DOCKER_USERNAME = "your-dockerhub-username"
#   .\scripts\publish-docker.ps1
# Optional: $env:IMAGE_TAG = "1.0.0"

$ErrorActionPreference = "Stop"

$username = $env:DOCKER_USERNAME
if (-not $username) {
    Write-Host "Set your Docker Hub username first:" -ForegroundColor Yellow
    Write-Host '  $env:DOCKER_USERNAME = "your-dockerhub-username"' -ForegroundColor Cyan
    exit 1
}

$tag = if ($env:IMAGE_TAG) { $env:IMAGE_TAG } else { "latest" }
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)

Write-Host "Building images as ${username}/mmb-ai-*:${tag} ..." -ForegroundColor Green
Set-Location $root

docker compose build

Write-Host "Pushing to Docker Hub (login required: docker login) ..." -ForegroundColor Green
docker compose push

Write-Host ""
Write-Host "Published:" -ForegroundColor Green
Write-Host "  docker.io/${username}/mmb-ai-backend:${tag}"
Write-Host "  docker.io/${username}/mmb-ai-frontend:${tag}"
Write-Host ""
Write-Host "Others can run:" -ForegroundColor Yellow
Write-Host "  DOCKER_USERNAME=${username} docker compose -f docker-compose.pull.yml up -d"
